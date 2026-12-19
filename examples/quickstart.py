"""Runnable quickstart for meetpulse."""

from __future__ import annotations

from meetpulse import (
    aggregate_blind_echo,
    score_meeting_entropy,
    track_team_homeostasis,
)


def main() -> None:
    entropy = score_meeting_entropy(
        [
            {
                "meeting_id": "sync-1",
                "attendees": 8,
                "duration_minutes": 60.0,
                "hourly_rate_usd": 100.0,
                "has_agenda": False,
                "has_owner": False,
            }
        ]
    )
    print("Meeting status:", entropy["status"], "burn_usd:", entropy["total_burn_usd"])

    echo = aggregate_blind_echo(
        [
            {"value": 5.0, "rationale": "standard"},
            {"value": 5.0, "rationale": "standard"},
            {"value": 5.0, "rationale": "standard"},
            {"value": 5.0, "rationale": "standard"},
            {"value": 30.0, "rationale": "legacy migration risk"},
        ],
        minority_z_threshold=1.2,
    )
    print("Blind echo:", echo["status"], "minorities:", echo["minority_count"])

    homeo = track_team_homeostasis([8.0, 7.5, 5.0, 4.0, 3.5], target=8.0, cusum_threshold=3.0)
    print("Homeostasis:", homeo["status"])


if __name__ == "__main__":
    main()
