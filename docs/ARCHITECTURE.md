# meetpulse — Architecture

`meetpulse` (`v1.0.2`, legacy alias `meeting-entropy-pulse`) is a zero-dependency Python `>=3.10` analytics engine with a Pure Safe Rust core (`meeting_entropy_core`, `#![forbid(unsafe_code)]`) for quantifying meeting burn (`n*(n-1)/2` Brooks channels), preserving dissenting estimates via **Blind-Echo** aggregation, and catching team confidence drift early via **CUSUM/EWMA** homeostasis tracking.

## System Topology & Dataflow

```text
+-------------------------------------------------------------------------+
|              Caller: Engineering Lead / Ops CI / AI Agent               |
|  `meetpulse` (`meeting-entropy-pulse`) | `meetpulse-mcp` (2026-07-28)   |
+------------------------------------+------------------------------------+
                                     |
                                     v
+-------------------------------------------------------------------------+
|                     src/meetpulse/engine.py                             |
|   - score_meeting_entropy(meetings) -> status, total_burn_usd           |
|   - Blind-Echo minority-preserving estimator                            |
|   - CUSUM/EWMA confidence drift tracker                                 |
+------------------------------------+------------------------------------+
                                     |
        +----------------------------+----------------------------+
        |                                                         |
        v                                                         v
+----------------------------------+   +----------------------------------+
|  src/meetpulse/rust_core/        |   |  Pure-Python Fallback            |
|  `meeting_entropy_core`          |   |  Exact parity when Rust binary   |
|  #![forbid(unsafe_code)] worker  |   |  is not compiled                 |
+----------------------------------+   +----------------------------------+
        |                                                         |
        +----------------------------+----------------------------+
                                     |
                                     v
             +-----------------------------------------------+
             |  Deterministic Local JSON Output (0 Egress)   |
             |  cli.py (`meetpulse`) & mcp_server.py         |
             +-----------------------------------------------+
```

## Module Breakdown

### 1. `src/meetpulse/engine.py` — Three Quantitative Signals
- **Brooks/Metcalfe Channel & Burn Profiler (`score_meeting_entropy`)**: Accepts meeting records (`meeting_id`, `attendees`, `duration_minutes`, `hourly_rate_usd`, `has_agenda`, `has_owner`) and computes quadratic communication channels (`n*(n-1)/2`), dollar burn, and agenda/owner hygiene verdicts.
- **Blind-Echo Minority-Preserving Estimator**: Protects independent and dissenting risk estimates from first-anchor bias instead of silently averaging them away.
- **CUSUM/EWMA Confidence Drift Tracker**: Detects subtle downward shifts in team-level confidence/morale time series before attrition or delivery stalls surface.

### 2. `src/meetpulse/rust_core/` & `rust/` — Pure Safe Rust Core
- `meeting_entropy_core` compiles with `#![forbid(unsafe_code)]` and zero unsafe blocks.
- Falls back automatically to exact-parity pure Python when the compiled Rust binary is absent.

### 3. `src/meetpulse/cli.py` and `src/meetpulse/mcp_server.py`
- **`cli.py`**: Registered under both `meetpulse` and legacy alias `meeting-entropy-pulse`, including `meetpulse benchmark`.
- **`mcp_server.py`**: Zero-dependency stdio JSON-RPC 2.0 MCP server (`2026-07-28`), also aliased as `meeting-entropy-pulse-mcp`.

## Input Record Schema (`score_meeting_entropy`)

| Field | Type | Meaning |
| :--- | :--- | :--- |
| `meeting_id` | `str` | Unique meeting identifier (meeting-level, not individual surveillance) |
| `attendees` | `int` | Headcount driving `n*(n-1)/2` Brooks communication channels |
| `duration_minutes` | `float` | Scheduled duration in minutes |
| `hourly_rate_usd` | `float` | Synthetic blended hourly rate (not payroll accounting data) |
| `has_agenda` | `bool` | Whether a structured agenda exists prior to the meeting |
| `has_owner` | `bool` | Whether a decision owner is assigned |

## Design Invariants

- **Zero External Network Calls:** 100% local, zero-egress execution protecting internal calendar metadata.
- **Meeting- & Team-Level Only:** Aggregates signals strictly at the meeting and team level—never surveils or ranks individual employees.
- **Deterministic Parity:** Pure Safe Rust worker and pure-Python fallback produce identical outputs for identical inputs.
- **Zero Runtime Dependencies:** Installs cleanly on stock Python `>=3.10` (`dependencies = []`).
- **Dual-Licensed Open Core:** Apache-2.0 for open-source and Community Seed (`<200` employees, `<$10M` revenue).

## Verification & Quality Gates

- `pytest -W error` (configured in `pyproject.toml`, Hypothesis property tests).
- `ruff check src tests` (line-length 100, Python 3.10 target).
- `mypy src/meetpulse`.
- `cargo build --manifest-path rust/Cargo.toml --release`.

## Failure Modes & Effects Analysis (AIAG-VDA FMEA)

| ID | Failure Mode | Potential Effect | Severity (1-10) | Mitigation |
| :--- | :--- | :--- | :---: | :--- |
| **FM-01** | High-attendee agenda-free syncs | Quadratic channel & budget burn | 8 | `score_meeting_entropy()` flags missing agenda/owner |
| **FM-02** | Loud first-anchor erases dissent | Unnoticed delivery/safety risk | 8 | Blind-Echo estimator preserves minority rationales |
| **FM-03** | Gradual morale drift ignored | Late attrition surprise | 7 | CUSUM/EWMA flags shift before crisis |
| **FM-04** | Individual employee surveillance | Privacy & trust violation | 10 | Strict meeting/team-level non-goal in `When NOT to Use` |
| **FM-05** | Synthetic rate treated as payroll | Accounting inaccuracy | 6 | Explicit non-goal; synthetic planning estimates only |
| **FM-06** | Rust binary missing in container | Runtime failure | 4 | Exact-parity pure-Python fallback |

## Operational Boundaries

- **Best Fit:** Engineering-ops audits of recurring sync load, Blind-Echo estimate aggregation, and CUSUM/EWMA team confidence tracking inside local CI or MCP loops.
- **Not a Replacement For:** Individual employee performance tracking or accounting-grade payroll systems.

## Python Package Entrypoints

- `meetpulse = "meetpulse.cli:main"` — Primary CLI entrypoint.
- `meetpulse-mcp = "meetpulse.mcp_server:main"` — Primary stdio MCP server.
- `meeting-entropy-pulse = "meetpulse.cli:main"` — Legacy CLI alias.
- `meeting-entropy-pulse-mcp = "meetpulse.mcp_server:main"` — Legacy MCP alias.

## Brooks Channel Scaling Reference (`n * (n - 1) / 2`)

| Attendees (`n`) | Pairwise Channels | Relative Overhead vs 2-Person Sync | Typical Hygiene Risk |
| :---: | :---: | :---: | :--- |
| 2 | 1 | `1x` | Low — direct 1:1 alignment |
| 4 | 6 | `6x` | Moderate — requires written agenda |
| 6 | 15 | `15x` | Elevated — assign single decision owner |
| 8 | 28 | `28x` | High — Blind-Echo dissent protection advised |
| 12 | 66 | `66x` | Severe — broadcast/async memo preferred |

## CUSUM / EWMA Drift Parameters

- **EWMA (Exponentially Weighted Moving Average):** Smooths noisy weekly team-confidence scores with recency weighting so sustained dips stand out from one-week variance.
- **CUSUM (Cumulative Sum):** Accumulates small negative deviations below the historical baseline mean and triggers a drift alert once cumulative loss crosses threshold `h`.
- **Blind-Echo Isolation:** Captures individual estimates prior to group discussion and surfaces minority rationales independently of the group mean.

## Related Documentation

- [README.md](../README.md) — Overview, Quickstart, CLI, SDK, and MCP configuration
- [COMPETITIVE_RESEARCH.md](COMPETITIVE_RESEARCH.md) — Ecosystem research, competitor profiles, and primary citations
- [LICENSE](../LICENSE) — Apache-2.0 license terms
