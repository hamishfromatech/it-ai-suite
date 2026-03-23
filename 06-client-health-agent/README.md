# 🏥 Client Health Agent

An AI-powered orchestrator that runs all MSP tools and generates consolidated client health reports. Perfect for MSPs managing multiple clients who need automated morning health checks.

## Features

- 🔄 **Orchestrates All Tools** - Runs log analyzer, network monitor, and metrics collector
- 🤖 **AI-Powered Summaries** - Uses local LLM to generate executive summaries
- 📊 **Health Scoring** - Calculates weighted health scores (A+ to F grade)
- 📋 **Action Items** - Prioritizes issues requiring immediate attention
- 📈 **Trend Tracking** - Monitors health changes over time
- 🔔 **Multi-Channel Alerts** - Email, Slack, Teams notifications
- 💻 **100% Local** - All data stays on-premise

## Quick Start with UV

```bash
# Install UV (if not already installed)
# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# Navigate to the agent
cd 06-client-health-agent

# Run health check
uv run client_health_agent.py --all

# Check specific client
uv run client_health_agent.py --client acme

# Save report as JSON
uv run client_health_agent.py --all --output json
```

## Prerequisites

1. Install Ollama: https://ollama.com
2. Pull a model: `ollama pull gemma3`
3. Configure clients in `config.yaml`

## Configuration

Edit `config.yaml` to define your clients:

```yaml
clients:
  - name: "Acme Corp"
    id: "acme"
    network: "192.168.1.0/24"
    log_path: "/var/log/acme"
    priority: "high"
  
  - name: "Globex Inc"
    id: "globex"
    network: "192.168.2.0/24"
    log_path: "/var/log/globex"
    priority: "medium"
```

## Usage

### Single Client Check

```bash
uv run client_health_agent.py --client acme
```

### All Clients

```bash
uv run client_health_agent.py --all
```

### Save Reports

```bash
# JSON output
uv run client_health_agent.py --all --output json

# Both console and JSON
uv run client_health_agent.py --all --output both
```

### Scheduled Checks

```bash
# Add to cron or Task Scheduler
# Morning health check at 6 AM
0 6 * * * cd /path/to/06-client-health-agent && uv run client_health_agent.py --all --output json
```

## How It Works

```
┌─────────────────────────────────────────────────────────────┐
│                    CLIENT HEALTH AGENT                       │
│                                                              │
│  1. Load client configuration                                │
│  2. Run each tool:                                           │
│     ├── Log Analyzer → Parse for anomalies                   │
│     ├── Network Monitor → Check for new/missing devices     │
│     └── AIOps Dashboard → Collect system metrics             │
│  3. Calculate health scores (weighted)                       │
│  4. Generate AI summary & recommendations                    │
│  5. Create action items for critical issues                  │
│  6. Display/save report                                      │
└─────────────────────────────────────────────────────────────┘
```

## Health Score Calculation

| Component | Weight | Factors |
|-----------|--------|---------|
| Log Anomalies | 20% | Critical/warning/error counts |
| Network Anomalies | 25% | New devices, missing devices, alerts |
| System Metrics | 35% | CPU, memory, disk usage |
| Open Tickets | 20% | Age, priority, count |

### Grade Scale

| Score | Grade | Status |
|-------|-------|--------|
| 95-100 | A+ | Excellent |
| 90-94 | A | Good |
| 85-89 | B+ | Above Average |
| 80-84 | B | Average |
| 75-79 | C+ | Below Average |
| 70-74 | C | Needs Attention |
| 65-69 | D+ | Poor |
| 60-64 | D | Critical |
| <60 | F | Emergency |

## Example Output

```
╭─────────────────────────────────────────────────────────────╮
│  🏥 Client Health Agent                                      │
│  Acme Corp Health Report                                     │
│  Generated: 2024-01-15T06:00:00                              │
╰─────────────────────────────────────────────────────────────╯

Overall Health Score: 87.5/100 (Grade: B+)

Component Scores:
┌─────────────────┬───────┬────────┐
│ Component       │ Score │ Status │
├─────────────────┼───────┼────────┤
│ Log Analysis    │ 92.0  │ ✓      │
│ Network Health  │ 85.0  │ ✓      │
│ System Metrics  │ 78.5  │ ⚠      │
│ Open Tickets    │ 95.0  │ ✓      │
└─────────────────┴───────┴────────┘

Current Metrics:
  CPU: 45.2%
  MEMORY: 72.8%
  DISK: 89.1%

Anomalies Detected: 3
  [HIGH] [network_monitor] New device detected: 192.168.1.47
  [MEDIUM] [log_analyzer] Authentication timeout spike
  [LOW] [log_analyzer] Certificate expiring in 30 days

Recommendations:
  1. Investigate new device 192.168.1.47 - verify authorization
  2. Address disk space warning - cleanup or expand storage
  3. Review authentication timeouts - check AD connectivity

Action Items:
  [HIGH] Investigate: New device detected (Due: 24 hours)
```

## MSP Use Cases

- **Morning Health Checks** - Automated 6 AM reports for all clients
- **Client Meetings** - Professional reports for QBRs
- **Proactive Monitoring** - Catch issues before clients notice
- **Trend Analysis** - Track client health over time
- **Resource Planning** - Identify clients needing more attention

## Integration with Other Tools

The agent orchestrates all existing MSP tools:

```python
from client_health_agent import ClientHealthAgent

agent = ClientHealthAgent()
report = agent.run_health_check("acme")
print(f"Health Score: {report.health_score.overall}")
print(f"Recommendations: {report.recommendations}")
```

## Notifications

Configure in `config.yaml`:

```yaml
notifications:
  email:
    enabled: true
    smtp_server: "smtp.yourcompany.com"
    smtp_port: 587
  
  slack:
    enabled: true
    webhook_url: "https://hooks.slack.com/..."
  
  teams:
    enabled: true
    webhook_url: "https://outlook.office.com/..."
```

## Troubleshooting

**Issue**: "Tool not found"
- Ensure you're running from the correct directory
- Check that tool paths in config.yaml are correct

**Issue**: "Ollama not available"
- Run: `ollama serve`
- Pull model: `ollama pull gemma3`

**Issue**: Reports not saving
- Check output_dir in config.yaml
- Ensure directory exists and is writable