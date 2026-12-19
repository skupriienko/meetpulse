"""Command-line interface for meetpulse (9 subcommands)."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from .engine import (
    aggregate_blind_echo,
    audit_pulse_bundle,
    compute_brooks_overhead,
    score_meeting_entropy,
    track_team_homeostasis,
)
from .license_guard import verify_license_token
from .rust_core import benchmark_backends


def _read_json_input(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _emit(data: Any, *, as_json: bool = True) -> None:
    if as_json:
        print(json.dumps(data, indent=2))
    else:
        for k, v in data.items():
            print(f"{k}: {v}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="meetpulse",
        description="Meeting Shannon-entropy profiler, Blind-Echo aggregator, and CUSUM/EWMA homeostasis tracker.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_ent = sub.add_parser(
        "entropy", help="Score meeting Shannon entropy, Brooks channels, and $ burn"
    )
    p_ent.add_argument("input_json", type=Path)
    p_ent.add_argument("--json", action="store_true")

    p_echo = sub.add_parser("blind-echo", help="Aggregate pre-meeting anonymous estimates")
    p_echo.add_argument("input_json", type=Path)
    p_echo.add_argument("--z-threshold", type=float, default=1.2)
    p_echo.add_argument("--json", action="store_true")

    p_hom = sub.add_parser("homeostasis", help="Detect CUSUM/EWMA confidence drift over pulses")
    p_hom.add_argument("input_json", type=Path)
    p_hom.add_argument("--target", type=float, default=None)
    p_hom.add_argument("--cusum-threshold", type=float, default=3.0)
    p_hom.add_argument("--json", action="store_true")

    p_aud = sub.add_parser("audit", help="Run full 3-check meeting & team pulse bundle audit")
    p_aud.add_argument("input_json", type=Path)
    p_aud.add_argument("--json", action="store_true")

    p_brk = sub.add_parser(
        "brooks", help="Compute Brooks/Metcalfe N*(N-1)/2 channels and hourly burn"
    )
    p_brk.add_argument("attendees", type=int)
    p_brk.add_argument("--rate", type=float, default=125.0)
    p_brk.add_argument("--json", action="store_true")

    p_ps = sub.add_parser("pulse-stats", help="Summarize pulse statistics from JSON")
    p_ps.add_argument("input_json", type=Path)
    p_ps.add_argument("--json", action="store_true")

    p_lic = sub.add_parser(
        "verify-license", help="Verify Community Seed or Commercial license token"
    )
    p_lic.add_argument("--token", default=None)
    p_lic.add_argument("--json", action="store_true")

    p_bench = sub.add_parser("benchmark", help="Benchmark Python fallback vs Pure Safe Rust worker")
    p_bench.add_argument("--iterations", type=int, default=200)
    p_bench.add_argument("--json", action="store_true")

    sub.add_parser("mcp", help="Run stdio JSON-RPC 2.0 MCP server (2026-07-28)")

    args = parser.parse_args(argv)
    if args.command == "entropy":
        payload = _read_json_input(args.input_json)
        meetings = payload["meetings"] if isinstance(payload, dict) else payload
        _emit(score_meeting_entropy(meetings), as_json=True)
        return 0
    if args.command == "blind-echo":
        payload = _read_json_input(args.input_json)
        estimates = payload["estimates"] if isinstance(payload, dict) else payload
        z_t = (
            float(payload.get("minority_z_threshold", args.z_threshold))
            if isinstance(payload, dict)
            else args.z_threshold
        )
        _emit(aggregate_blind_echo(estimates, minority_z_threshold=z_t), as_json=True)
        return 0
    if args.command == "homeostasis":
        payload = _read_json_input(args.input_json)
        pulses = payload["pulses"] if isinstance(payload, dict) else payload
        tgt = payload.get("target", args.target) if isinstance(payload, dict) else args.target
        c_t = (
            float(payload.get("cusum_threshold", args.cusum_threshold))
            if isinstance(payload, dict)
            else args.cusum_threshold
        )
        _emit(track_team_homeostasis(pulses, target=tgt, cusum_threshold=c_t), as_json=True)
        return 0
    if args.command == "audit":
        payload = _read_json_input(args.input_json)
        _emit(audit_pulse_bundle(payload), as_json=True)
        return 0
    if args.command == "brooks":
        _emit(compute_brooks_overhead(args.attendees, hourly_rate_usd=args.rate), as_json=True)
        return 0
    if args.command == "pulse-stats":
        payload = _read_json_input(args.input_json)
        pulses = payload["pulses"] if isinstance(payload, dict) else payload
        _emit(track_team_homeostasis(pulses), as_json=True)
        return 0
    if args.command == "verify-license":
        _emit(verify_license_token(args.token), as_json=True)
        return 0
    if args.command == "benchmark":
        _emit(benchmark_backends(args.iterations), as_json=True)
        return 0
    if args.command == "mcp":
        from .mcp_server import run_stdio_server

        run_stdio_server()
        return 0
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
