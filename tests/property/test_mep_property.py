"""Property-based tests (Hypothesis) for invariants and Rust/Python parity."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st

from meetpulse import (
    aggregate_blind_echo,
    score_meeting_entropy,
    track_team_homeostasis,
    using_rust_backend,
)


@given(
    attendees=st.integers(min_value=0, max_value=20),
    has_agenda=st.booleans(),
    has_owner=st.booleans(),
)
@settings(max_examples=25)
def test_entropy_invariants_and_parity(attendees: int, has_agenda: bool, has_owner: bool) -> None:
    meetings = [
        {
            "meeting_id": "m",
            "attendees": attendees,
            "has_agenda": has_agenda,
            "has_owner": has_owner,
        }
    ]
    py_res = score_meeting_entropy(meetings, backend="python")
    assert py_res["max_brooks_channels"] == (
        attendees * (attendees - 1) // 2 if attendees > 1 else 0
    )
    assert 0.0 <= py_res["avg_entropy_score"] <= 100.0
    if using_rust_backend():
        assert score_meeting_entropy(meetings, backend="rust") == py_res


@given(
    vals=st.lists(
        st.floats(min_value=1.0, max_value=100.0, allow_nan=False, allow_infinity=False),
        min_size=0,
        max_size=10,
    ),
)
@settings(max_examples=25)
def test_blind_echo_and_homeostasis_parity(vals: list[float]) -> None:
    py_echo = aggregate_blind_echo(vals, backend="python")
    py_hom = track_team_homeostasis(vals, backend="python")
    if using_rust_backend():
        assert aggregate_blind_echo(vals, backend="rust") == py_echo
        assert track_team_homeostasis(vals, backend="rust") == py_hom
