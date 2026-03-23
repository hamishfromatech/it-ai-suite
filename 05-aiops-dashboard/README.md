# 📊 AI-Powered AIOps Dashboard

A local, AI-enhanced monitoring dashboard for IT operations. Collects metrics from various sources, detects anomalies, forecasts trends, and provides AI-generated insights - all running on-premise.

## Features

- 📈 **Metrics Collection** - CPU, Memory, Disk, Network metrics (via psutil)
- 🤖 **AI Insights** - Local LLM analyzes metrics and provides recommendations
- 📊 **Anomaly Detection** - Time-series anomaly detection on system metrics
- 🔮 **Forecasting** - Predict future resource usage with ML
- 📉 **Visualizations** - Terminal charts and sparklines
- 🔔 **Smart Alerts** - Alert fatigue reduction with ML-based filtering
- 💻 **100% Local** - No cloud dependencies

## Quick Start with UV (Recommended)

### Install UV
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Setup
```bash
# Install Ollama and a model
ollama pull gemma3

# Clone repository
git clone https://github.com/it-companies/ai-suite
cd ai-suite/05-aiops-dashboard

# Start dashboard with UV (auto-installs psutil, scikit-learn, ollama)
uv run aiops_dashboard.py --dashboard
```

### Install as Package
```bash
uv pip install -e .

# Run via entry point
aiops-dashboard
# or shortcut
aiops
# or just
dashboard
```

## Requirements

```bash
# With UV (auto-installed)
uv run aiops_dashboard.py --dashboard

# Traditional install
pip install -r requirements.txt
```

## Prerequisites

1. Install Ollama: https://ollama.com
2. Pull a model: `ollama pull gemma3`

## Usage

### With UV (Recommended)

```bash
# Interactive terminal dashboard
uv run aiops_dashboard.py --dashboard

# Or monitor specific metrics
uv run aiops_dashboard.py --metrics cpu,memory,disk --interval 30

# Collect metrics once with AI analysis
uv run aiops_dashboard.py --collect --ai-insights

# Analyze historical data
uv run aiops_dashboard.py --analyze metrics_history.json --ai-insights
```

### Traditional

```bash
# Start Dashboard
python aiops_dashboard.py --dashboard

# Collect Metrics
python aiops_dashboard.py --collect --output metrics.json

# Collection with AI analysis
python aiops_dashboard.py --collect --ai-insights

# Analyze Historical Data
python aiops_dashboard.py --analyze metrics_history.json --ai-insights
```

## Dashboard Views

### 1. Real-time Metrics

```
┌─────────────────────────────────────────────────┐
│           AIOps Dashboard - Client: ACME        │
├─────────────────────────────────────────────────┤
│                                                 │
│ CPU Usage:    ████████████░░░░ 56%             │
│ Memory:       ██████████████░░ 68%             │
│ Disk:        ██████░░░░░░░░░░ 35%              │
│ Network:     ████████████░░░░ 52%              │
│                                                 │
│ [Anomalies: 0] [Last Update: 14:32:05]          │
└─────────────────────────────────────────────────┘
```

### 2. AI Analysis Panel

```
┌─────────────────────────────────────────────────┐
│ 🤖 AI Insights                                  │
├─────────────────────────────────────────────────┤
│ Current Status: HEALTHY                        │
│                                                 │
│ Analysis:                                       │
│ • Memory usage trending upward (12% increase)  │
│ • CPU utilization within normal range          │
│ • No security anomalies detected               │
│                                                 │
│ Recommendations:                                │
│ • Monitor memory growth over next 4 hours      │
│ • Consider reviewing memory-intensive processes│
└─────────────────────────────────────────────────┘
```

## How It Works

1. **Data Collection** - Fetches metrics from psutil
2. **Time Series Analysis** - Rolling averages, trend detection
3. **Anomaly Detection** - Isolation Forest on time-series
4. **AI Analysis** - Local LLM provides root cause analysis
5. **Visualization** - Terminal-based charts with sparklines

## Configuration

Edit `config.yaml`:

```yaml
# Metrics collection
metrics:
  local:
    cpu: true
    memory: true
    disk: true
    network: true
    processes: true
  
# Dashboard settings
dashboard:
  refresh_interval: 30
  max_history_hours: 24
  
# Anomaly detection
anomaly_detection:
  contamination: 0.05
  window_size: 10
  threshold: 0.8
  
# AI insights
ai:
  model: "gemma3"
  analysis_interval: 300  # Seconds between AI analysis
```

## MSP Use Cases

- **Client Infrastructure Monitoring** - Monitor all client servers from single dashboard
- **Capacity Planning** - AI forecasting for resource planning
- **Incident Management** - Correlated alerts reduce noise
- **Client Reporting** - Generate reports with AI insights
- **Proactive Maintenance** - Predict issues before they occur

## Metrics Collected

### System Metrics
- **CPU**: Usage %, Load average, Per-core usage
- **Memory**: Usage %, Available, Swap usage
- **Disk**: Usage %, I/O operations, Free space
- **Network**: Bytes in/out, Packets, Errors
- **Processes**: Count, Top consumers

### Derived Metrics
- **Trends**: Growth rates, change rates
- **Anomalies**: Score, severity, duration
- **Forecasts**: Predicted values (next 1-4h)
- **Health Score**: Overall system health (0-100)

## AI Analysis Examples

### Scenario: Memory Leak Detected

```
🤖 AI Analysis:

Findings:
• Memory usage growing at 2.3 MB/min over past 2 hours
• Pattern consistent with memory leak
• Process nginx showing highest growth rate

Root Cause Analysis:
• Likely: Web application accumulating objects
• Recommend: Profile application memory usage

Risk Level: MEDIUM
```

## Performance

- **Collection**: ~100ms per data point
- **Analysis**: ~500-2000ms for AI insights
- **Dashboard**: Updates every 30 seconds
- **Storage**: ~10MB per day for typical system
