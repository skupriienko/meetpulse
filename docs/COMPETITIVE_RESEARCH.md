# meetpulse — Competitive Research (2024–2026)

## Executive Summary

Engineering organizations looking to quantify meeting overhead and protect team focus typically choose among **real-time meeting cost calculators** (`Data-Forge-Solutions/meeting_cost_tracker`, `olpeh/meeting-price-calculator`, `jdouty/meeting-cost-calculator`), **hosted calendar-analytics platforms**, or **pulse survey tools**. Cost calculators track live ticking dollar totals without agenda hygiene, minority-estimate preservation, or statistical drift detection, while hosted SaaS analytics require uploading sensitive calendar metadata to third-party clouds. `meetpulse` (`v1.0.2`) fills the **zero-egress, local Python + Pure Safe Rust niche** combining Brooks/Metcalfe burn profiling, Blind-Echo minority preservation, and CUSUM/EWMA drift detection with a `2026-07-28` stdio MCP server.

## Key Research & Ecosystem Findings (Cited)

1. **Real-Time Terminal Cost Trackers (`Data-Forge-Solutions/meeting_cost_tracker`):** Rust TUI tracker estimating live meeting cost from salary categories and elapsed time with TOML persistence (<https://github.com/Data-Forge-Solutions/meeting_cost_tracker>).
2. **Web-Based Meeting Price Calculators (`olpeh/meeting-price-calculator`, `jdouty/meeting-cost-calculator`):** Lightweight TypeScript/web utilities illustrating role-based meeting spend in real time (<https://github.com/olpeh/meeting-price-calculator>, <https://github.com/jdouty/meeting-cost-calculator>).
3. **Brooks's Law Quadratic Communication Channels:** As meeting headcount `n` grows, pairwise communication paths scale as `n*(n-1)/2`, rapidly diluting agenda clarity and decision velocity.
4. **Anchoring Bias in Group Estimation:** Unstructured live discussions allow the first loud estimate to anchor the room and silence minority risk signals; Blind-Echo aggregation preserves dissenting rationales explicitly.
5. **CUSUM & EWMA Statistical Process Control:** Cumulative Sum (CUSUM) and Exponentially Weighted Moving Average (EWMA) charts detect small, persistent downward shifts in team confidence much earlier than lagging quarterly surveys.
6. **Zero-Egress Privacy for Calendar & Team Metrics:** Local execution with zero network calls prevents exposing sensitive organizational structure, salaries, or morale time series to external vendors.

## Competitor & Adjacent Ecosystem Profiles

### 1. `Data-Forge-Solutions/meeting_cost_tracker`
- **Stack:** Rust terminal UI (TUI) with TOML attendee/category persistence.
- **Strengths:** Crisp real-time cost tracking during live calls, fast native Rust execution, local-first privacy.
- **Weaknesses:** Focuses on live ticking dollar totals; does not model Brooks channel scaling, Blind-Echo minority preservation, CUSUM/EWMA drift, or expose a stdio MCP server.

### 2. `olpeh/meeting-price-calculator` & `jdouty/meeting-cost-calculator`
- **Stack:** Lightweight browser/TypeScript web calculators.
- **Strengths:** Zero-install visual awareness for ad-hoc team demos of meeting expense.
- **Weaknesses:** Interactive single-meeting calculators rather than batch CI/CD analyzers with Python SDK, Rust core, or drift tracking.

### 3. Hosted Calendar-Analytics Platforms
- **Stack:** Cloud SaaS integrating with Google Workspace / Microsoft Graph APIs.
- **Strengths:** Automated organization-wide calendar ingestion, focus-time heatmaps, and executive dashboards.
- **Weaknesses:** Cloud data egress of internal calendar graphs, recurring per-seat licensing, and no Blind-Echo or CUSUM/EWMA primitives.

### 4. Periodic Pulse Survey Platforms
- **Stack:** Hosted HR/engagement survey tools.
- **Strengths:** Captures qualitative feedback and long-term longitudinal benchmarks across departments.
- **Weaknesses:** Lagging indicators (monthly/quarterly), averages out minority dissenting estimates, and introduces survey fatigue.

## Competitive Comparison Matrix (8 Dimensions)

| Dimension | `meetpulse` | `meeting_cost_tracker` | Web Calculators | Calendar Analytics | Survey Tools |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **1. Runtime Footprint** | Zero deps (Python + Rust) | Rust TUI binary | Browser JS | Cloud SaaS | Cloud SaaS |
| **2. Offline Privacy (Zero Egress)** | 100% local | 100% local | Local browser | Cloud upload | Cloud upload |
| **3. Brooks `n*(n-1)/2` + Burn** | Built-in (`score_meeting_entropy`) | Cost only | Cost only | Time/cost | None |
| **4. Blind-Echo Minority Preservation** | Built-in | None | None | None | Averaged out |
| **5. CUSUM / EWMA Drift Detection** | Built-in | None | None | Basic trends | Lagging |
| **6. Automated Google/MS Graph Sync** | No (JSON input) | No | No | Native | Native |
| **7. Live Ticking Call TUI** | No (batch/API) | Native | Native | Dashboard | No |
| **8. Built-In Stdio MCP Server** | Native (`2026-07-28`) | None | None | None | None |

## When Competitors Are Strictly Superior

- **Choose `Data-Forge-Solutions/meeting_cost_tracker`** when you want an interactive live Rust TUI ticking clock displaying meeting spend during a call.
- **Choose `olpeh/meeting-price-calculator` or `jdouty/meeting-cost-calculator`** for quick, zero-install browser demos of meeting cost.
- **Choose hosted calendar-analytics platforms** when leadership needs automated Google Calendar / Microsoft Graph ingestion and company-wide dashboards.
- **Choose pulse survey platforms** when collecting open-ended qualitative employee feedback across large organizations.

## Architectural Deep-Dive: Three Signals Beyond Simple Dollar Burn

Simple `attendees * duration * rate` calculators miss the organizational mechanics behind wasted meetings:
1. **Quadratic Entropy (`n*(n-1)/2`):** An 8-person sync carries `28` pairwise channels—missing `has_agenda` or `has_owner` multiplies coordination waste.
2. **Blind-Echo Dissent Preservation:** Surfaces minority risk estimates separately instead of letting loud first-anchors dominate the mean.
3. **CUSUM/EWMA Homeostasis:** Detects subtle, persistent downward drift in team confidence weeks before quarterly surveys reflect attrition risk.

## Threat Model & Non-Goals

- **In Scope:** Meeting-level Brooks channel and synthetic burn profiling, agenda/owner hygiene flags, Blind-Echo minority estimate preservation, and CUSUM/EWMA team confidence drift detection.
- **Out of Scope:** Individual employee surveillance or ranking, accounting-grade payroll calculations, and live Google/Microsoft Calendar OAuth syncing.

## Adoption & Integration Checklist

1. Install `meetpulse` (`pip install "git+https://github.com/skupriienko/meetpulse.git"`, zero runtime deps).
2. Optionally build the Pure Safe Rust worker (`cargo build --manifest-path rust/Cargo.toml --release`).
3. Run `python examples/quickstart.py` and `meetpulse benchmark` to verify local Rust/Python parity.
4. Feed anonymized meeting-level JSON snapshots into `score_meeting_entropy()`.
5. Track weekly team-level confidence series through CUSUM/EWMA drift detection.
6. Register `meetpulse-mcp` (`MCP 2026-07-28`) for AI engineering-ops agents.

## Frequently Asked Architectural Questions

- **Should `meetpulse` be used to rank individual employees?** No. It strictly aggregates meeting-level and team-level signals.
- **Are `hourly_rate_usd` burn figures accounting-grade?** No. They are synthetic planning estimates for comparing recurring sync load.
- **Is Rust required?** No. `rust/src/` accelerates computation when built, while pure Python serves as an exact-parity fallback.
- **Are legacy CLI aliases still supported?** Yes—both `meeting-entropy-pulse` and `meeting-entropy-pulse-mcp` remain installed.
- **What MCP protocol version is supported?** `meetpulse-mcp` implements stdio JSON-RPC 2.0 (`2026-07-28`) with zero external network calls.

## Research Limitations & Future Work

- **Calendar ICS Import Helpers:** Optional offline `.ics` parsing would reduce manual JSON preparation without adding OAuth cloud egress.
- **Agenda Quality Heuristics:** Extending boolean `has_agenda` to check for explicit timeboxes and decision criteria.
- **Visualization Export:** Generating lightweight SVG CUSUM/EWMA control charts directly from pure stdlib.
- **Multi-Currency Rate Tables:** Supporting synthetic EUR/GBP/USD blended rate presets for global engineering teams.

## Evidence Notes & Methodology

- Open-source calculator references cite public GitHub repositories (`Data-Forge-Solutions/meeting_cost_tracker`, `olpeh/meeting-price-calculator`, `jdouty/meeting-cost-calculator`).
- Local API symbols and CLI aliases match `src/meetpulse/` and `pyproject.toml` (`v1.0.2`).
- No speculative productivity gains or unverified vendor pricing metrics are claimed.

## Verified Primary Sources (2024–2026)

1. **`Data-Forge-Solutions/meeting_cost_tracker`** (Rust TUI meeting cost tracker) — <https://github.com/Data-Forge-Solutions/meeting_cost_tracker>
2. **`olpeh/meeting-price-calculator`** (TypeScript meeting price calculator) — <https://github.com/olpeh/meeting-price-calculator>
3. **`jdouty/meeting-cost-calculator`** (Web meeting cost estimator) — <https://github.com/jdouty/meeting-cost-calculator>
4. **Brooks's Law** (Communication channels `n*(n-1)/2`) — <https://en.wikipedia.org/wiki/Brooks%27s_law>
5. **CUSUM Control Chart** (Statistical drift detection) — <https://en.wikipedia.org/wiki/CUSUM>
6. **Model Context Protocol (MCP)** — <https://modelcontextprotocol.io/>

## Meeting-Cost Formula Comparison

| Tool | Cost Formula | Channel Entropy | Minority Dissent | Confidence Drift |
| :--- | :--- | :---: | :---: | :---: |
| **`meetpulse`** | `attendees * duration * rate` | `n*(n-1)/2` Brooks | Blind-Echo | CUSUM / EWMA |
| **`meeting_cost_tracker`** | Live elapsed timer * salaries | None | None | None |
| **`meeting-price-calculator`** | Tiered role rates * timer | None | None | None |
| **Calendar Analytics** | Duration * headcount | Time-in-sync % | None | Trendline |

## Recommended Meeting Hygiene Cadence

- **Before Recurring Sync:** Verify `has_agenda = True` and `has_owner = True` before inviting `>=6` attendees.
- **During Risk Reviews:** Collect independent estimates via Blind-Echo before discussing numbers aloud to prevent anchoring.
- **Weekly Retrospectives:** Plot team-level confidence snapshots through CUSUM/EWMA to catch drift early without individual surveillance.
- **Quarterly Pruning:** Rank recurring series by `total_burn_usd` and convert high-channel, low-decision syncs into async memos.

## Related Documentation

- [README.md](../README.md) — Overview, Quickstart, CLI, SDK, and MCP configuration
- [ARCHITECTURE.md](ARCHITECTURE.md) — System topology, module breakdown, and AIAG-VDA FMEA
- [LICENSE](../LICENSE) — Apache-2.0 license terms
- [examples/quickstart.py](../examples/quickstart.py) — Runnable quickstart script
- [pyproject.toml](../pyproject.toml) — Package metadata, CLI aliases, and quality checks
