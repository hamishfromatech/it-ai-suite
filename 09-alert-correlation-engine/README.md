# 🔔 Alert Correlation Engine

Reduces alert fatigue by correlating related alerts, calculating business impact, and suggesting root causes. Perfect for MSPs drowning in monitoring alerts.

## Features

- 🔀 **Alert Deduplication** - Removes duplicate alerts within time windows
- 🔗 **Alert Correlation** - Groups related alerts into incidents
- 📊 **Impact Scoring** - Calculates business impact based on multiple factors
- 🎯 **Priority Assignment** - Automatically assigns priority levels
- 🔍 **Root Cause Analysis** - AI-powered root cause suggestions
- 💡 **Action Suggestions** - Recommends remediation steps
- 📈 **Learning** - Learns from technician feedback

## Quick Start with UV

```bash
# Navigate to the engine
cd 09-alert-correlation-engine

# Run with demo data
uv run alert_correlation.py --demo

# Process alerts from file
uv run alert_correlation.py --input alerts.json

# Save results to file
uv run alert_correlation.py --input alerts.json --output results.json
```

## Prerequisites

1. Install Ollama: https://ollama.com
2. Pull a model: `ollama pull gemma3`
3. Install scikit-learn: `pip install scikit-learn` (for ML correlation)

## Alert Input Format

```json
[
  {
    "id": "alert-001",
    "timestamp": "2024-01-15T10:30:00",
    "source": "monitoring-server-1",
    "system": "web-server-1",
    "alert_type": "outage",
    "severity": "critical",
    "message": "Web server not responding",
    "client": "acme",
    "environment": "production"
  },
  {
    "id": "alert-002",
    "timestamp": "2024-01-15T10:30:05",
    "source": "monitoring-server-1",
    "system": "web-server-1",
    "alert_type": "timeout",
    "severity": "high",
    "message": "Connection timeout to web server",
    "client": "acme",
    "environment": "production"
  }
]
```

## How It Works

```
┌─────────────────────────────────────────────────────────────────┐
│                    ALERT CORRELATION PIPELINE                    │
│                                                                  │
│  1. INGEST        2. DEDUPLICATE    3. CORRELATE                │
│  ┌─────────┐      ┌─────────────┐    ┌─────────────┐            │
│  │ Alerts  │ ──▶ │ Remove      │ ──▶ │ Group      │            │
│  │ (JSON)  │      │ Duplicates  │     │ Related    │            │
│  └─────────┘      └─────────────┘    └─────────────┘            │
│                                              │                   │
│  4. CALCULATE IMPACT    5. ASSIGN PRIORITY   │                   │
│  ┌─────────────────┐    ┌─────────────────┐  │                   │
│  │ Business Impact │ ──▶ │ Priority Level  │  │                   │
│  │ Score (0-100)   │    │ (Critical-Info) │  │                   │
│  └─────────────────┘    └─────────────────┘  │                   │
│                                              │                   │
│  6. ANALYZE ROOT CAUSE                       │                   │
│  ┌─────────────────────────────────────────┐ │                   │
│  │ AI-Powered Root Cause Analysis          │◀┘                   │
│  │ + Suggested Actions                     │                     │
│  └─────────────────────────────────────────┘                     │
└─────────────────────────────────────────────────────────────────┘
```

## Correlation Strategies

| Strategy | Weight | Description |
|----------|--------|-------------|
| Same Source | 0.3 | Alerts from same monitoring source |
| Same System | 0.4 | Alerts affecting same system |
| Similar Content | 0.3 | Similar message content (TF-IDF) |
| Causal | 0.5 | Known causal relationships |

## Impact Scoring

Factors that contribute to impact score:

| Factor | Points |
|--------|--------|
| Critical Alert | 30 |
| High Alert | 20 |
| Medium Alert | 10 |
| Low Alert | 5 |
| Production System | 10 |
| Staging System | 5 |
| Enterprise Client | 10 |
| Business Hours | 1.5x multiplier |

## Priority Levels

| Level | Min Score | Response Time | Escalation |
|-------|-----------|---------------|------------|
| Critical | 80 | 15 minutes | Yes |
| High | 60 | 1 hour | Yes |
| Medium | 40 | 4 hours | No |
| Low | 20 | 24 hours | No |
| Info | 0 | 1 week | No |

## Example Output

```
╭─────────────────────────────────────────────────────────────────╮
│  🔔 Alert Correlation Engine                                    │
│  Total Alerts: 50                                               │
│  Unique Alerts: 35                                             │
│  Suppressed: 15                                                │
│  Incidents: 3                                                  │
│  Processing Time: 0.42s                                        │
╰─────────────────────────────────────────────────────────────────╯

Incident abc12345
  Priority: CRITICAL
  Impact Score: 85.5
  Alerts: 12
  Systems: web-server-1, db-server-1, app-server-1
  Root Cause: Web server outage causing cascading failures
  
  Suggested Actions:
    1. Check web server status and logs
    2. Verify database connectivity
    3. Review recent deployments
    4. Check network connectivity between services
```

## Configuration

Edit `config.yaml` to customize:

```yaml
# Correlation settings
correlation:
  time_window: 300  # seconds
  similarity_threshold: 0.7
  
# Impact scoring
impact:
  system_weights:
    production: 10
    staging: 5
    development: 1
  
# Priority levels
prioritization:
  levels:
    critical:
      min_score: 80
      response_time: 15
      escalation: true
```

## Root Cause Patterns

The engine recognizes common patterns:

| Pattern | Indicators | Suggested Actions |
|---------|------------|-------------------|
| Cascade Failure | Multiple alerts, dependency chain | Identify initial failure, restore in reverse order |
| Network Issue | Timeouts, connection errors | Check network devices, DNS, firewall |
| Resource Exhaustion | High CPU/memory/disk | Identify processes, scale resources |

## MSP Use Cases

- **Alert Fatigue Reduction** - Turn 1000 alerts into 10 incidents
- **Faster Response** - Priority-based routing
- **Root Cause Discovery** - AI-powered analysis
- **SLA Compliance** - Response time tracking
- **Team Efficiency** - Focus on what matters

## Integration

Use as a Python module:

```python
from alert_correlation import AlertCorrelationEngine, Alert

engine = AlertCorrelationEngine()

# Create alerts
alerts = [
    Alert(
        id="alert-001",
        timestamp="2024-01-15T10:30:00",
        source="monitoring",
        system="web-server-1",
        alert_type="outage",
        severity="critical",
        message="Server down"
    )
]

# Process
result = engine.process_alerts(alerts)

# Get incidents
for incident in result.incidents:
    print(f"Incident {incident.id}: {incident.priority}")
    print(f"Root cause: {incident.root_cause}")
```

## Troubleshooting

**Issue**: "scikit-learn not available"
- Install: `pip install scikit-learn`
- Correlation will use simpler algorithm without it

**Issue**: "Ollama not available"
- Run: `ollama serve`
- Root cause analysis will use pattern matching instead

**Issue**: Low correlation accuracy
- Adjust `similarity_threshold` in config
- Add custom correlation patterns
- Tune strategy weights

## Best Practices

1. **Tune time window** based on your alert volume
2. **Adjust weights** for your environment
3. **Add custom patterns** for known issues
4. **Review suppressed alerts** periodically
5. **Provide feedback** to improve learning