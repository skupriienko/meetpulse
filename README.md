# Meeting Entropy Pulse

Meeting Shannon-entropy & Brooks/Metcalfe burn profiler, Blind-Echo anti-anchoring aggregator, and CUSUM/EWMA team confidence homeostasis tracker.

[![CI](https://github.com/skupriienko/meeting-entropy-pulse/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/meeting-entropy-pulse/actions/workflows/ci.yml) [![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB.svg?logo=python&logoColor=white)](https://www.python.org/) [![Safe Rust](https://img.shields.io/badge/rust-%23![forbid(unsafe__code)]-DEA584.svg?logo=rust&logoColor=black)](rust/Cargo.toml) [![Zero Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-2ea44f.svg)](pyproject.toml) [![MCP 2026-07-28](https://img.shields.io/badge/MCP-2026--07--28-6f42c1.svg)](https://modelcontextprotocol.io/) [![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE) [![Try Live](https://img.shields.io/badge/Try%20Live-skupriienko.github.io%2F%23ai--lab-ff69b4.svg)](https://skupriienko.github.io/#ai-lab)

## Why It Exists & First-Principles Architecture

Unstructured meetings silently drain engineering capacity through Brook's Law communication overhead ($N(N-1)/2$ channels) and cognitive anchoring during group estimation. `meeting-entropy-pulse` quantifies agenda/speaker entropy, aggregates blind pre-meeting inputs without anchoring bias, and tracks team confidence homeostasis with CUSUM/EWMA control charts.

| Module | Responsibility |
| :--- | :--- |
| `engine.py` / `fallback.py` | Shannon entropy, Brooks/Metcalfe overhead, Blind-Echo aggregation, and CUSUM/EWMA homeostasis |
| `worker.py` | Leak-free line-delimited JSON stdio client for Pure Safe Rust `meeting-entropy-worker` |
| `models.py` | Typed telemetry reports and audit bundle structures |
| `cli.py` | 9-subcommand CLI (`entropy`, `blind-echo`, `homeostasis`, `audit`, `brooks`, `pulse-stats`, `verify-license`, `benchmark`, `mcp`) |
| `mcp_server.py` | Zero-dependency stdio JSON-RPC 2.0 MCP server (`2026-07-28`) |
| `license_guard.py` | Offline and online HMAC-SHA256 commercial license verification |
| `rust/` | Pure Safe Rust (`#![forbid(unsafe_code)]`) core worker with deterministic Python parity |

## Installation

```bash
pip install "git+https://github.com/skupriienko/meeting-entropy-pulse.git"
```

Optional Pure Safe Rust worker build:

```bash
cargo build --release --manifest-path rust/Cargo.toml
```

## CLI Quickstart

```bash
python -m meeting_entropy_pulse.cli entropy meeting.json
python -m meeting_entropy_pulse.cli blind-echo responses.json
python -m meeting_entropy_pulse.cli homeostasis pulse_series.json
python -m meeting_entropy_pulse.cli brooks --attendees 12 --hourly-rate 120 --minutes 60
```

## Python API Quickstart

```python
from meeting_entropy_pulse import (
    score_meeting_entropy,
    aggregate_blind_echo,
    track_team_homeostasis,
    compute_brooks_overhead,
)

overhead = compute_brooks_overhead(attendees=8, duration_minutes=45, hourly_rate=110.0)
echo = aggregate_blind_echo([{"author": "a", "score": 3}, {"author": "b", "score": 8}])
```

## MCP Server Configuration

`meeting-entropy-pulse` ships a zero-dependency stdio JSON-RPC 2.0 MCP server (`2026-07-28`) exposing: `mep_score_entropy`, `mep_aggregate_blind_echo`, `mep_track_homeostasis`, `mep_compute_brooks`, `mep_audit_bundle`, `mep_pulse_summary`, `mep_verify_license`, `mep_benchmark`.

```json
{
  "mcpServers": {
    "meeting-entropy-pulse": {
      "command": "meeting-entropy-pulse-mcp",
      "args": []
    }
  }
}
```

## License

Licensed under **Apache-2.0** (see [LICENSE](LICENSE)).

- **Community Seed Tier:** Free for individuals, open-source projects, and organizations with `<200 employees` and `<$10M` annual revenue.
- **Commercial & Enterprise SLA:** Organizations exceeding those thresholds or requiring priority support, custom integrations, or compliance SLAs should review [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md).
