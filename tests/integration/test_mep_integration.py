"""Integration tests for CLI (9 commands), MCP server (8 tools), and Rust worker."""
from __future__ import annotations

import json
from pathlib import Path

from meeting_entropy_pulse import cli, using_rust_backend
from meeting_entropy_pulse.mcp_server import PROTOCOL_VERSION, TOOLS, handle_rpc_request


def test_rust_worker_binary_is_available() -> None:
    assert using_rust_backend() is True


def test_cli_all_commands(tmp_path: Path) -> None:
    m_file = tmp_path / "meetings.json"
    m_file.write_text(json.dumps({"meetings": [{"meeting_id": "m1", "attendees": 5}]}), encoding="utf-8")
    assert cli.main(["entropy", str(m_file), "--json"]) == 0

    e_file = tmp_path / "echo.json"
    e_file.write_text(json.dumps({"estimates": [5.0, 5.0, 20.0]}), encoding="utf-8")
    assert cli.main(["blind-echo", str(e_file), "--json"]) == 0

    p_file = tmp_path / "pulses.json"
    p_file.write_text(json.dumps({"pulses": [7.0, 7.0, 4.0, 3.0]}), encoding="utf-8")
    assert cli.main(["homeostasis", str(p_file), "--json"]) == 0
    assert cli.main(["pulse-stats", str(p_file), "--json"]) == 0

    aud_file = tmp_path / "audit.json"
    aud_file.write_text(
        json.dumps({"meetings": [], "estimates": [], "pulses": [7.0, 7.0]}),
        encoding="utf-8",
    )
    assert cli.main(["audit", str(aud_file), "--json"]) == 0
    assert cli.main(["brooks", "6", "--json"]) == 0
    assert cli.main(["verify-license", "--json"]) == 0
    assert cli.main(["benchmark", "--iterations", "5", "--json"]) == 0


def test_mcp_initialize_and_eight_tools() -> None:
    init_resp = handle_rpc_request({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
    assert init_resp is not None
    assert init_resp["result"]["protocolVersion"] == PROTOCOL_VERSION

    list_resp = handle_rpc_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
    assert list_resp is not None
    assert len(list_resp["result"]["tools"]) == 8
    assert len(TOOLS) == 8

    calls = [
        ("mep_score_entropy", {"meetings": []}),
        ("mep_aggregate_blind_echo", {"estimates": []}),
        ("mep_track_homeostasis", {"pulses": []}),
        ("mep_compute_brooks", {"attendees": 5}),
        ("mep_audit_bundle", {"bundle": {"meetings": [], "estimates": [], "pulses": []}}),
        ("mep_pulse_summary", {"pulses": [7.0, 7.0]}),
        ("mep_verify_license", {}),
        ("mep_benchmark", {"iterations": 5}),
    ]
    for idx, (tool_name, args) in enumerate(calls, start=10):
        resp = handle_rpc_request(
            {
                "jsonrpc": "2.0",
                "id": idx,
                "method": "tools/call",
                "params": {"name": tool_name, "arguments": args},
            }
        )
        assert resp is not None
        assert resp["result"]["isError"] is False
