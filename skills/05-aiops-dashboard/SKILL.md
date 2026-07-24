---
name: AIOps Dashboard
description: This skill should be used when the user asks to "collect system metrics", "run the aiops dashboard", "monitor system health", "get ai insights on metrics", or mentions AIOps, system metrics, CPU/memory/disk monitoring, or trend forecasting.
version: 1.0.0
---

# AIOps Dashboard

Collect system metrics and generate AI-powered insights using a local LLM.

## Capabilities

- CPU, memory, disk, and network metrics
- Anomaly detection on time-series data
- AI-generated insights and trend forecasting
- 100% local processing

## Process

1. Collect metrics.
2. Optionally request AI insights.
3. Review dashboard output or exported data.

## Quick Start

```bash
uv run 05-aiops-dashboard/aiops_dashboard.py --collect --ai-insights
```

## Dependencies

- Ollama with `gemma3`
- `ollama`, `scikit-learn`, `psutil`
