"""Unit tests for meeting-entropy-pulse."""
from __future__ import annotations

from meeting_entropy_pulse import (
    aggregate_blind_echo,
    audit_pulse_bundle,
    compute_brooks_overhead,
    issue_offline_token,
    score_meeting_entropy,
    track_team_homeostasis,
    verify_license_token,
)


def test_score_meeting_entropy_calculates_brooks_and_burn() -> None:
    meetings = [
        {
            "meeting_id": "sync-1",
            "attendees": 8,
            "duration_minutes": 60.0,
            "hourly_rate_usd": 100.0,
            "has_agenda": False,
            "has_owner": False,
        }
    ]
    res = score_meeting_entropy(meetings, backend="python")
    assert res["max_brooks_channels"] == 28
    assert res["total_burn_usd"] == 800.0
    assert res["status"] == "high_entropy"
    assert res["critical_meetings"] == ["sync-1"]


def test_aggregate_blind_echo_preserves_minority() -> None:
    estimates = [
        {"value": 5.0, "rationale": "standard"},
        {"value": 5.0, "rationale": "standard"},
        {"value": 5.0, "rationale": "standard"},
        {"value": 5.0, "rationale": "standard"},
        {"value": 30.0, "rationale": "legacy migration risk"},
    ]
    res = aggregate_blind_echo(estimates, minority_z_threshold=1.2, backend="python")
    assert res["status"] == "minority_preserved"
    assert res["minority_count"] == 1
    assert res["minority_views"][0]["rationale"] == "legacy migration risk"


def test_track_team_homeostasis_detects_drift() -> None:
    res = track_team_homeostasis([8.0, 7.5, 5.0, 4.0, 3.5], target=8.0, cusum_threshold=3.0, backend="python")
    assert res["status"] == "drift_detected"
    assert res["drift_count"] >= 1
    assert res["drift_events"][0]["direction"] == "down"


def test_brooks_audit_and_license() -> None:
    brk = compute_brooks_overhead(6, hourly_rate_usd=100.0)
    assert brk["brooks_channels"] == 15
    assert brk["hourly_burn_usd"] == 600.0

    tok = issue_offline_token("acme", "team")
    ver = verify_license_token(tok)
    assert ver["valid"] is True
    assert ver["org"] == "acme"

    bundle = {
        "meetings": [{"meeting_id": "m1", "attendees": 2, "has_agenda": True, "has_owner": True}],
        "estimates": [10.0, 10.0],
        "pulses": [7.0, 7.0, 7.0],
    }
    aud = audit_pulse_bundle(bundle, backend="python")
    assert aud["overall_healthy"] is True
