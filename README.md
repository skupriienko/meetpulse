# meetpulse

![Version](https://img.shields.io/badge/version-1.0.1-blue.svg) [![CI](https://github.com/skupriienko/meetpulse/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/meetpulse/actions/workflows/ci.yml) ![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg) ![License: Apache-2.0](https://img.shields.io/badge/license-Apache--2.0-green.svg) ![Rust Core](https://img.shields.io/badge/rust-pure%20safe%20core-orange.svg)

Expose high-burn, agenda-free meetings, preserve dissenting estimates against anchoring, and catch team confidence drift early — zero-dependency Python with a Pure Safe Rust core.

## The Problem Meeting Burn, Anchoring & Confidence Drift

Recurring syncs quietly burn engineering budgets as attendee counts grow quadratically (`n*(n-1)/2` Brooks channels), while loud first-anchors erase dissenting risk estimates and gradual morale drops go unnoticed until attrition hits. `meetpulse` quantifies meeting burn, isolates minority rationales via Blind-Echo aggregation, and tracks CUSUM/EWMA homeostasis locally with zero external dependencies.

## Installation

```bash
pip install "git+https://github.com/skupriienko/meetpulse.git"

# Optional Pure Safe Rust worker build (falls back to exact-parity pure Python automatically)
cargo build --manifest-path rust/Cargo.toml --release
```

## Quickstart

Deterministic `meetpulse` workflows and examples for **Quickstart** are documented below.

### CLI

```bash
meetpulse --help
meetpulse benchmark
```

Legacy alias `meeting-entropy-pulse` is also installed.

### Python API

```python
from meetpulse import score_meeting_entropy

res = score_meeting_entropy(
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
print(res["status"], res["total_burn_usd"])
```

See [examples/quickstart.py](examples/quickstart.py) for a full runnable example.

### MCP Server (Stdio JSON-RPC 2.0)

```json
{
  "mcpServers": {
    "meetpulse": {
      "command": "meetpulse-mcp",
      "args": []
    }
  }
}
```

## Technical Architecture & Specialist Reference

- **`engine.py` & `rust_core/` (`meeting_entropy_core`)**: Brooks/Metcalfe channel & dollar-burn profiler, Blind-Echo minority-preserving estimator, and CUSUM/EWMA confidence drift tracker. Runs in Pure Safe Rust (`#![forbid(unsafe_code)]`) with exact pure-Python fallback parity.
- **`cli.py` & `mcp_server.py`**: Deterministic CLI and stdio JSON-RPC 2.0 MCP server (`2026-07-28`) with zero external network calls.

## Competitive Comparison Matrix

| Capability | `meetpulse` | Calendar Analytics SaaS | Survey Tools |
| :--- | :--- | :--- | :--- |
| Brooks/Metcalfe burn profiling | Yes (Pure Safe Rust) | Paid SaaS | No |
| Blind-Echo minority preservation | Yes | No | Averaged out |
| CUSUM/EWMA drift detection | Yes | Basic trends | Lagging |
| Local zero-egress MCP | Yes (`meetpulse-mcp`) | Cloud telemetry | Cloud |

See [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## When NOT to Use

- Do not use `meetpulse` to surveil or rank individual employees; it aggregates meeting-level and team-level signals.
- Do not treat synthetic hourly-rate burn estimates as accounting-grade payroll figures.

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Dual-licensed under **Apache-2.0** for open-source and **Community Seed** usage (`< 200` employees and `< $10M` annual revenue), and a commercial license for larger organizations. See [LICENSE](LICENSE) and [LICENSE-COMMERCIAL.md](LICENSE-COMMERCIAL.md) for details.
