---
name: Network Anomaly Monitor
description: This skill should be used when the user asks to "scan the network", "detect network anomalies", "monitor network traffic", "run network monitor", or mentions network scanning, nmap, rogue devices, or network security monitoring.
version: 1.0.0
---

# Network Anomaly Monitor

Detect unusual network activity and security threats by scanning with nmap and applying ML anomaly detection.

## Capabilities

- Network scanning with nmap
- Baseline learning and anomaly detection
- Rogue device detection
- 100% local processing

## Process

1. Set the target network.
2. Create a baseline.
3. Check for anomalies against the baseline.

## Quick Start

```bash
uv run 04-network-anomaly-monitor/network_monitor.py --target 192.168.1.0/24 --baseline
uv run 04-network-anomaly-monitor/network_monitor.py --target 192.168.1.0/24 --check-anomalies
```

## Dependencies

- `nmap` installed and on PATH
- `scikit-learn`, `python-nmap`
