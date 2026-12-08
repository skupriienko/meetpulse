# meetpulse Specification

## Scope
`meetpulse` profiles meeting communication overhead and dollar burn (Brooks/Metcalfe channels and Shannon entropy), preserves minority estimates against anchoring bias via Blind-Echo aggregation, and tracks team confidence homeostasis with CUSUM/EWMA control charts.

## Components
1. **Meeting Entropy & Burn Profiler (`engine.py`, `rust_core`)**: Computes Brooks channel count `n*(n-1)/2`, attendee-hour burn, and agenda/owner hygiene flags.
2. **Blind-Echo Aggregator (`engine.py`, `rust_core`)**: Identifies and preserves statistical minority rationales (`minority_z_threshold`) before group anchoring collapses them.
3. **CUSUM/EWMA Homeostasis Tracker (`engine.py`, `rust_core`)**: Detects sustained downward drift in team confidence or pulse series.

## Interfaces
- **CLI**: `meetpulse` (alias `meeting-entropy-pulse`).
- **MCP**: `meetpulse-mcp` (alias `meeting-entropy-pulse-mcp`, stdio JSON-RPC 2.0, `2026-07-28`).
