---
name: Log Analyzer
description: This skill should be used when the user asks to "analyze logs", "detect log anomalies", "find anomalies in logs", "run log analyzer", or mentions log analysis, anomaly detection, isolation forest, or system log review.
version: 1.0.0
---

# Log Analyzer

Detect anomalies in system and application logs using machine learning (Isolation Forest). All processing stays local.

## Capabilities

- Parse syslog, Apache, JSON, and custom log formats
- Detect anomalies with Isolation Forest
- Cluster and summarize log patterns
- Export anomalies to CSV or JSON

## Process

1. Point the analyzer at a log file.
2. Configure contamination rate and output format.
3. Run the analyzer to get anomalies and summary.

## Quick Start

```bash
uv run 01-log-analyzer/log_analyzer.py --log-file /var/log/syslog --output anomalies.csv
```

## Dependencies

- `scikit-learn`
- `matplotlib`
- `pandas`, `numpy`
