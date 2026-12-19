"""Rust-first dispatch layer with exact pure-Python fallback parity."""

from __future__ import annotations

import time
from collections.abc import Sequence
from typing import Any

from . import fallback
from .worker import call_worker, find_worker_binary


def using_rust_backend() -> bool:
    return find_worker_binary() is not None


def _dispatch(op: str, payload: dict[str, Any], backend: str) -> dict[str, Any] | None:
    if backend == "python":
        return None
    if backend in ("auto", "rust"):
        res = call_worker(op, payload)
        if res is not None:
            return res
        if backend == "rust":
            raise RuntimeError("Rust worker binary 'meeting-entropy-worker' is unavailable")
        return None
    raise ValueError(f"Unknown backend {backend!r}; expected 'auto', 'rust', or 'python'.")


def ping_raw(*, backend: str = "auto") -> dict[str, Any]:
    res = _dispatch("ping", {}, backend)
    return res if res is not None else fallback.ping()


def score_meeting_entropy_raw(
    meetings: Sequence[Any],
    *,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(m) if hasattr(m, "items") else m for m in meetings]
    res = _dispatch("score_meeting_entropy", {"meetings": norm}, backend)
    return res if res is not None else fallback.score_meeting_entropy(norm)


def aggregate_blind_echo_raw(
    estimates: Sequence[Any],
    *,
    minority_z_threshold: float = 1.2,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = [dict(e) if hasattr(e, "items") else e for e in estimates]
    payload: dict[str, Any] = {
        "estimates": norm,
        "minority_z_threshold": float(minority_z_threshold),
    }
    res = _dispatch("aggregate_blind_echo", payload, backend)
    return (
        res
        if res is not None
        else fallback.aggregate_blind_echo(norm, minority_z_threshold=minority_z_threshold)
    )


def track_team_homeostasis_raw(
    pulses: Sequence[Any],
    *,
    target: float | None = None,
    alpha: float = 0.3,
    cusum_threshold: float = 3.0,
    backend: str = "auto",
) -> dict[str, Any]:
    norm = list(pulses)
    payload: dict[str, Any] = {
        "pulses": norm,
        "alpha": float(alpha),
        "cusum_threshold": float(cusum_threshold),
    }
    if target is not None:
        payload["target"] = float(target)
    res = _dispatch("track_team_homeostasis", payload, backend)
    return (
        res
        if res is not None
        else fallback.track_team_homeostasis(
            norm,
            target=target,
            alpha=alpha,
            cusum_threshold=cusum_threshold,
        )
    )


def benchmark_backends(iterations: int = 200) -> dict[str, Any]:
    iters = max(1, min(int(iterations), 5000))
    meetings = [
        {
            "meeting_id": "m1",
            "attendees": 8,
            "duration_minutes": 60,
            "hourly_rate_usd": 100,
            "has_agenda": False,
            "has_owner": False,
        }
    ]
    estimates = [
        {"value": 5, "rationale": "a"},
        {"value": 5, "rationale": "b"},
        {"value": 30, "rationale": "risk"},
    ]
    pulses = [8.0, 7.5, 5.0, 4.0, 3.5]

    t0 = time.perf_counter()
    for _ in range(iters):
        fallback.score_meeting_entropy(meetings)
        fallback.aggregate_blind_echo(estimates)
        fallback.track_team_homeostasis(pulses, target=8.0)
    py_us = ((time.perf_counter() - t0) / iters) * 1_000_000.0

    rust_avail = using_rust_backend()
    rust_us: float | None = None
    if rust_avail:
        r_iters = min(iters, 100)
        t1 = time.perf_counter()
        for _ in range(r_iters):
            score_meeting_entropy_raw(meetings, backend="rust")
            aggregate_blind_echo_raw(estimates, backend="rust")
            track_team_homeostasis_raw(pulses, target=8.0, backend="rust")
        rust_us = ((time.perf_counter() - t1) / r_iters) * 1_000_000.0

    return {
        "iterations": iters,
        "rust_available": rust_avail,
        "python_us_per_iter": round(py_us, 2),
        "rust_us_per_iter": round(rust_us, 2) if rust_us is not None else None,
        "backend_active": "rust" if rust_avail else "python",
    }
