"""Zero-dependency Stdio JSON-RPC 2.0 MCP Server (protocolVersion 2026-07-28) for meetpulse."""

from __future__ import annotations

import json
import sys
from typing import Any, TextIO

from .engine import (
    aggregate_blind_echo,
    audit_pulse_bundle,
    compute_brooks_overhead,
    score_meeting_entropy,
    track_team_homeostasis,
)
from .license_guard import verify_license_token
from .rust_core import benchmark_backends

SERVER_NAME = "meetpulse-mcp"
SERVER_VERSION = "1.0.0"
PROTOCOL_VERSION = "2026-07-28"
MAX_STDIN_LINE_BYTES = 4_194_304

TOOLS: list[dict[str, Any]] = [
    {
        "name": "mep_score_entropy",
        "description": "Score meeting Shannon entropy, Brooks channels, and hourly $ burn.",
        "inputSchema": {
            "type": "object",
            "required": ["meetings"],
            "properties": {"meetings": {"type": "array"}},
        },
    },
    {
        "name": "mep_aggregate_blind_echo",
        "description": "Aggregate pre-meeting anonymous estimates and preserve minority views.",
        "inputSchema": {
            "type": "object",
            "required": ["estimates"],
            "properties": {
                "estimates": {"type": "array"},
                "minority_z_threshold": {"type": "number"},
            },
        },
    },
    {
        "name": "mep_track_homeostasis",
        "description": "Detect CUSUM/EWMA confidence drift over 1-question team pulses.",
        "inputSchema": {
            "type": "object",
            "required": ["pulses"],
            "properties": {
                "pulses": {"type": "array"},
                "target": {"type": "number"},
                "alpha": {"type": "number"},
                "cusum_threshold": {"type": "number"},
            },
        },
    },
    {
        "name": "mep_compute_brooks",
        "description": "Compute Brooks/Metcalfe N*(N-1)/2 channels and hourly burn.",
        "inputSchema": {
            "type": "object",
            "required": ["attendees"],
            "properties": {"attendees": {"type": "integer"}, "hourly_rate_usd": {"type": "number"}},
        },
    },
    {
        "name": "mep_audit_bundle",
        "description": "Run full 3-check meeting & team pulse bundle audit.",
        "inputSchema": {
            "type": "object",
            "required": ["bundle"],
            "properties": {"bundle": {"type": "object"}},
        },
    },
    {
        "name": "mep_pulse_summary",
        "description": "Compute pulse homeostasis summary for a team confidence sequence.",
        "inputSchema": {
            "type": "object",
            "required": ["pulses"],
            "properties": {"pulses": {"type": "array"}},
        },
    },
    {
        "name": "mep_verify_license",
        "description": "Verify Community Seed or commercial license token.",
        "inputSchema": {"type": "object", "properties": {"token": {"type": "string"}}},
    },
    {
        "name": "mep_benchmark",
        "description": "Benchmark Python fallback vs Pure Safe Rust worker.",
        "inputSchema": {"type": "object", "properties": {"iterations": {"type": "integer"}}},
    },
]


def _call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
    if name == "mep_score_entropy":
        return score_meeting_entropy(args["meetings"])
    if name == "mep_aggregate_blind_echo":
        return aggregate_blind_echo(
            args["estimates"],
            minority_z_threshold=float(args.get("minority_z_threshold", 1.2)),
        )
    if name == "mep_track_homeostasis":
        return track_team_homeostasis(
            args["pulses"],
            target=args.get("target"),
            alpha=float(args.get("alpha", 0.3)),
            cusum_threshold=float(args.get("cusum_threshold", 3.0)),
        )
    if name == "mep_compute_brooks":
        return compute_brooks_overhead(
            int(args["attendees"]),
            hourly_rate_usd=float(args.get("hourly_rate_usd", 125.0)),
        )
    if name == "mep_audit_bundle":
        return audit_pulse_bundle(args["bundle"])
    if name == "mep_pulse_summary":
        return track_team_homeostasis(args["pulses"])
    if name == "mep_verify_license":
        return verify_license_token(args.get("token"))
    if name == "mep_benchmark":
        return benchmark_backends(int(args.get("iterations", 200)))
    raise KeyError(f"Unknown tool {name!r}")


def handle_rpc_request(req: dict[str, Any]) -> dict[str, Any] | None:
    req_id = req.get("id")
    method = req.get("method")
    if method == "notifications/initialized":
        return None
    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": PROTOCOL_VERSION,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = req.get("params") or {}
        try:
            payload = _call_tool(str(params.get("name", "")), dict(params.get("arguments") or {}))
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(payload)}],
                    "isError": False,
                },
            }
        except (KeyError, TypeError, ValueError, OSError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps({"error": str(exc)})}],
                    "isError": True,
                },
            }
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def run_stdio_server(stdin: TextIO | None = None, stdout: TextIO | None = None) -> None:
    in_stream = stdin or sys.stdin
    out_stream = stdout or sys.stdout
    for line in in_stream:
        if len(line.encode("utf-8")) > MAX_STDIN_LINE_BYTES:
            resp: dict[str, Any] | None = {
                "jsonrpc": "2.0",
                "id": None,
                "error": {"code": -32600, "message": "Request line exceeds 4 MiB guard"},
            }
        else:
            raw = line.strip()
            if not raw:
                continue
            try:
                req = json.loads(raw)
                resp = handle_rpc_request(req)
            except json.JSONDecodeError as exc:
                resp = {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": str(exc)},
                }
        if resp is not None:
            out_stream.write(json.dumps(resp) + "\n")
            out_stream.flush()


def main() -> None:
    run_stdio_server()


if __name__ == "__main__":
    main()
