"""Mutation-killing boundary tests for meetpulse."""

from __future__ import annotations

from meetpulse import (
    aggregate_blind_echo,
    score_meeting_entropy,
    track_team_homeostasis,
)


def test_entropy_agenda_and_owner_penalty_deltas() -> None:
    with_both = score_meeting_entropy(
        [{"attendees": 2, "has_agenda": True, "has_owner": True}], backend="python"
    )
    no_agenda = score_meeting_entropy(
        [{"attendees": 2, "has_agenda": False, "has_owner": True}], backend="python"
    )
    assert no_agenda["avg_entropy_score"] > with_both["avg_entropy_score"]


def test_blind_echo_empty_and_uniform() -> None:
    empty = aggregate_blind_echo([], backend="python")
    assert empty["status"] == "empty"
    uniform = aggregate_blind_echo([5.0, 5.0, 5.0], backend="python")
    assert uniform["minority_count"] == 0
    assert uniform["anchoring_risk"] == "low"


def test_homeostasis_upward_vs_downward_drift() -> None:
    up = track_team_homeostasis(
        [5.0, 8.0, 9.0, 9.5], target=5.0, cusum_threshold=3.0, backend="python"
    )
    assert up["drift_events"][0]["direction"] == "up"
    down = track_team_homeostasis(
        [8.0, 4.0, 3.0, 2.0], target=8.0, cusum_threshold=3.0, backend="python"
    )
    assert down["drift_events"][0]["direction"] == "down"
