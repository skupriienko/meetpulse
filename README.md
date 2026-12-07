# meeting-entropy-pulse

Zero-dependency meeting Shannon-entropy & Brooks/Metcalfe burn profiler, Blind-Echo anti-anchoring aggregator, and CUSUM/EWMA team confidence homeostasis tracker with a Pure Safe Rust core (`#![forbid(unsafe_code)]`), Python fallback parity, 9-command CLI, and stdio MCP server (`protocolVersion: 2026-07-28`).

## Core Capabilities

1. **Meeting Entropy Profiler (`score_meeting_entropy`)**: Computes meeting Shannon entropy, missing-agenda/missing-owner penalties, Brooks/Metcalfe `N*(N-1)/2` coordination overhead, and hourly `$` burn rate.
2. **Blind-Echo Aggregator (`aggregate_blind_echo`)**: Computes pre-meeting anonymous estimate dispersion and preserves minority views to prevent anchoring.
3. **Team Homeostasis Tracker (`track_team_homeostasis`)**: CUSUM/EWMA drift detector over 1-question team confidence pulses.

## Architecture

- **Pure Safe Rust Worker (`rust/`)**: `meeting-entropy-worker` with `#![forbid(unsafe_code)]` and zero external crates.
- **Python Package (`src/meeting_entropy_pulse/`)**: Exact fallback parity (`MEP_DISABLE_RUST=1` forces pure Python), HMAC-SHA256 `license_guard.py`, 9-command CLI (`cli.py`), and 8-tool stdio JSON-RPC 2.0 MCP server (`mcp_server.py`, 4 MiB line guard).
- **5-Tier Tests (`tests/`)**: `unit`, `property`, `mutation`, `fuzz`, and `integration`.

## License

Apache-2.0 open-source core ([LICENSE](LICENSE), [NOTICE](NOTICE)) with commercial team/enterprise tier ([LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md)).
