"""Pure-Python fallback algorithms with exact parity to meeting-entropy-worker."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from typing import Any


def _round4(v: float) -> float:
    return round(v, 4)


def ping() -> dict[str, Any]:
    return {"worker": "python-fallback", "version": "1.0.0", "forbid_unsafe": True}


def score_meeting_entropy(meetings: Sequence[Any]) -> dict[str, Any]:
    total_burn = 0.0
    total_entropy = 0.0
    max_channels = 0
    critical_meetings: list[str] = []
    results: list[dict[str, Any]] = []

    for idx, item in enumerate(meetings):
        if not isinstance(item, Mapping):
            raise TypeError(f"Meeting at index {idx} must be a mapping")
        mid = str(item.get("meeting_id", "")).strip() or f"mtg-{idx}"
        raw_att = item.get("attendees", 1)
        if isinstance(raw_att, Sequence) and not isinstance(raw_att, (str, bytes)):
            n = len(raw_att)
        else:
            n = max(0, int(raw_att))

        duration_min = max(0.0, float(item.get("duration_minutes", 60.0)))
        rate = max(0.0, float(item.get("hourly_rate_usd", 125.0)))
        has_agenda = bool(item.get("has_agenda", False))
        has_owner = bool(item.get("has_owner", False))

        raw_shares = item.get("topic_shares")
        if isinstance(raw_shares, Sequence) and not isinstance(raw_shares, (str, bytes)):
            vals = [
                float(x)
                for x in raw_shares
                if isinstance(x, (int, float)) and not isinstance(x, bool) and float(x) > 0.0
            ]
            total_s = sum(vals)
            if total_s > 0.0:
                shannon = sum(-(v / total_s) * math.log2(v / total_s) for v in vals)
            else:
                shannon = math.log2(max(2, n)) if not has_agenda else 1.0
        else:
            shannon = math.log2(max(2, n)) if not has_agenda else 1.0

        brooks = n * (n - 1) // 2 if n > 1 else 0
        max_channels = max(max_channels, brooks)
        burn_usd = _round4(n * (duration_min / 60.0) * rate)
        penalty = (
            (25.0 if not has_agenda else 0.0)
            + (20.0 if not has_owner else 0.0)
            + min(30.0, brooks * 0.5)
        )
        entropy_score = _round4(min(100.0, shannon * 15.0 + penalty))

        if entropy_score >= 70.0:
            critical_meetings.append(mid)
            grade = "critical"
        elif entropy_score >= 45.0:
            grade = "high"
        else:
            grade = "healthy"

        total_burn += burn_usd
        total_entropy += entropy_score
        results.append(
            {
                "meeting_id": mid,
                "attendees": n,
                "brooks_channels": brooks,
                "burn_usd": burn_usd,
                "shannon_entropy": _round4(shannon),
                "entropy_score": entropy_score,
                "grade": grade,
            }
        )

    count = len(meetings)
    avg_entropy = _round4(total_entropy / count) if count > 0 else 0.0
    status = "high_entropy" if avg_entropy >= 45.0 else "healthy"

    return {
        "meeting_count": count,
        "total_burn_usd": _round4(total_burn),
        "avg_entropy_score": avg_entropy,
        "max_brooks_channels": max_channels,
        "critical_meetings": critical_meetings,
        "results": results,
        "status": status,
    }


def aggregate_blind_echo(
    estimates: Sequence[Any],
    *,
    minority_z_threshold: float = 1.2,
) -> dict[str, Any]:
    z_thresh = max(0.1, float(minority_z_threshold))
    items: list[tuple[float, str]] = []
    for idx, raw in enumerate(estimates):
        if isinstance(raw, Mapping):
            val = raw.get("value")
            if not isinstance(val, (int, float)) or isinstance(val, bool):
                raise TypeError(f"Estimate at index {idx} missing numeric 'value'")
            rat = str(raw.get("rationale", "")).strip()
            items.append((float(val), rat))
        elif isinstance(raw, (int, float)) and not isinstance(raw, bool):
            items.append((float(raw), ""))
        else:
            raise TypeError(f"Estimate at index {idx} must be number or mapping")

    n = len(items)
    if n == 0:
        return {
            "count": 0,
            "mean": 0.0,
            "median": 0.0,
            "std_dev": 0.0,
            "dispersion_cv": 0.0,
            "minority_count": 0,
            "minority_views": [],
            "anchoring_risk": "low",
            "status": "empty",
        }

    mean = sum(v for v, _ in items) / n
    sorted_vals = sorted(v for v, _ in items)
    median = (
        sorted_vals[n // 2] if n % 2 == 1 else (sorted_vals[n // 2 - 1] + sorted_vals[n // 2]) / 2.0
    )
    var = sum((v - mean) ** 2 for v, _ in items) / n
    std_dev = math.sqrt(var)
    cv = _round4(std_dev / abs(mean)) if abs(mean) > 1e-9 else 0.0

    minority_views: list[dict[str, Any]] = []
    if std_dev > 1e-9:
        for v, rat in items:
            z = abs(v - mean) / std_dev
            if z >= z_thresh:
                minority_views.append(
                    {"value": _round4(v), "z_score": _round4(z), "rationale": rat}
                )

    if cv >= 0.4:
        anchoring_risk = "high"
    elif cv >= 0.2:
        anchoring_risk = "moderate"
    else:
        anchoring_risk = "low"
    status = "minority_preserved" if minority_views else "consensus"

    return {
        "count": n,
        "mean": _round4(mean),
        "median": _round4(median),
        "std_dev": _round4(std_dev),
        "dispersion_cv": cv,
        "minority_count": len(minority_views),
        "minority_views": minority_views,
        "anchoring_risk": anchoring_risk,
        "status": status,
    }


def track_team_homeostasis(
    pulses: Sequence[Any],
    *,
    target: float | None = None,
    alpha: float = 0.3,
    cusum_threshold: float = 3.0,
) -> dict[str, Any]:
    eff_alpha = min(1.0, max(0.01, float(alpha)))
    thresh = max(0.1, float(cusum_threshold))
    vals: list[float] = []
    for idx, p in enumerate(pulses):
        if not isinstance(p, (int, float)) or isinstance(p, bool):
            raise TypeError(f"Pulse at index {idx} must be a number")
        vals.append(float(p))

    if target is not None:
        eff_target = float(target)
    elif vals:
        k = min(len(vals), 3)
        eff_target = sum(vals[:k]) / k
    else:
        eff_target = 7.0

    ewma = eff_target
    cusum_pos = 0.0
    cusum_neg = 0.0
    max_pos = 0.0
    max_neg = 0.0
    slack = 0.5
    drift_events: list[dict[str, Any]] = []

    for i, x in enumerate(vals):
        ewma = eff_alpha * x + (1.0 - eff_alpha) * ewma
        cusum_pos = max(0.0, cusum_pos + (x - eff_target - slack))
        cusum_neg = max(0.0, cusum_neg + (eff_target - x - slack))
        max_pos = max(max_pos, cusum_pos)
        max_neg = max(max_neg, cusum_neg)
        if cusum_pos >= thresh or cusum_neg >= thresh:
            direction = "up" if cusum_pos >= thresh else "down"
            drift_events.append(
                {
                    "index": i,
                    "value": _round4(x),
                    "ewma": _round4(ewma),
                    "direction": direction,
                }
            )

    status = "drift_detected" if drift_events else "homeostatic"
    return {
        "sample_count": len(vals),
        "target": _round4(eff_target),
        "final_ewma": _round4(ewma),
        "max_cusum_pos": _round4(max_pos),
        "max_cusum_neg": _round4(max_neg),
        "drift_count": len(drift_events),
        "drift_events": drift_events,
        "status": status,
    }
