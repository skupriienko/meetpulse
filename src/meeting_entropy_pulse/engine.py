"""Core meeting-entropy-pulse engine."""
from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

from .rust_core import (
    aggregate_blind_echo_raw,
    score_meeting_entropy_raw,
    track_team_homeostasis_raw,
)


def score_meeting_entropy(
    meetings: Sequence[Any],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    """Compute meeting Shannon entropy, agenda/owner penalties, Brooks overhead, and $ burn."""
    return score_meeting_entropy_raw(meetings, backend=backend)


def aggregate_blind_echo(
    estimates: Sequence[Any],
    *,
    minority_z_threshold: float = 1.2,
    backend: str = "auto",
) -> dict[str, Any]:
    """Aggregate pre-meeting anonymous estimates and preserve minority views."""
    return aggregate_blind_echo_raw(
        estimates,
        minority_z_threshold=minority_z_threshold,
        backend=backend,
    )


def track_team_homeostasis(
    pulses: Sequence[Any],
    *,
    target: float | None = None,
    alpha: float = 0.3,
    cusum_threshold: float = 3.0,
    backend: str = "auto",
) -> dict[str, Any]:
    """Detect CUSUM/EWMA confidence drift over 1-question team pulses."""
    return track_team_homeostasis_raw(
        pulses,
        target=target,
        alpha=alpha,
        cusum_threshold=cusum_threshold,
        backend=backend,
    )


def compute_brooks_overhead(attendees: int, hourly_rate_usd: float = 125.0) -> dict[str, Any]:
    """Compute Brooks/Metcalfe N*(N-1)/2 channels and hourly burn for a headcount."""
    n = max(0, int(attendees))
    channels = n * (n - 1) // 2 if n > 1 else 0
    hourly_burn = round(n * float(hourly_rate_usd), 4)
    return {
        "attendees": n,
        "brooks_channels": channels,
        "hourly_burn_usd": hourly_burn,
    }


def audit_pulse_bundle(bundle: Mapping[str, Any], *, backend: str = "auto") -> dict[str, Any]:
    """Run all 3 meeting & team pulse checks over a composite bundle."""
    entropy = score_meeting_entropy(bundle.get("meetings", []), backend=backend)
    echo = aggregate_blind_echo(
        bundle.get("estimates", []),
        minority_z_threshold=float(bundle.get("minority_z_threshold", 1.2)),
        backend=backend,
    )
    homeostasis = track_team_homeostasis(
        bundle.get("pulses", []),
        target=bundle.get("target"),
        alpha=float(bundle.get("alpha", 0.3)),
        cusum_threshold=float(bundle.get("cusum_threshold", 3.0)),
        backend=backend,
    )
    healthy = (
        entropy["status"] == "healthy"
        and homeostasis["status"] == "homeostatic"
    )
    return {
        "overall_healthy": healthy,
        "entropy": entropy,
        "blind_echo": echo,
        "homeostasis": homeostasis,
    }
