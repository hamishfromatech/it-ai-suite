---
name: Alert Correlation Engine
description: This skill should be used when the user asks to "correlate alerts", "reduce alert fatigue", "find root cause", "run alert correlation", or mentions alert deduplication, incident correlation, business impact scoring, or alert prioritization.
version: 1.0.0
---

# Alert Correlation Engine

Reduce alert fatigue by correlating alerts into incidents and identifying root causes.

## Capabilities

- Alert deduplication
- Correlation into incidents
- Business impact scoring
- AI root cause analysis
- Prioritized action suggestions

## Process

1. Provide alerts as JSON input or use demo data.
2. Run correlation.
3. Review incidents, root cause, and recommended actions.

## Quick Start

```bash
uv run 09-alert-correlation-engine/alert_correlation.py --input alerts.json --output results.json
uv run 09-alert-correlation-engine/alert_correlation.py --demo
```

## Dependencies

- Ollama with `gemma3`
- `ollama`, `pyyaml`, `rich`, `scikit-learn`, `numpy`
