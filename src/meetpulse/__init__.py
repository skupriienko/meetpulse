"""Zero-dependency meeting entropy profiler and team homeostasis tracker with Pure Safe Rust core."""

from __future__ import annotations

from .engine import (
    aggregate_blind_echo,
    audit_pulse_bundle,
    compute_brooks_overhead,
    score_meeting_entropy,
    track_team_homeostasis,
)
from .license_guard import issue_offline_token, verify_license_token
from .rust_core import benchmark_backends, using_rust_backend

__version__ = "1.0.2"

__all__ = [
    "__version__",
    "aggregate_blind_echo",
    "audit_pulse_bundle",
    "benchmark_backends",
    "compute_brooks_overhead",
    "issue_offline_token",
    "score_meeting_entropy",
    "track_team_homeostasis",
    "using_rust_backend",
    "verify_license_token",
]
