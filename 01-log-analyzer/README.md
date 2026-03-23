# 🔍 AI-Powered Log Analyzer

A local, privacy-focused log analysis tool for IT companies and MSPs. Uses machine learning (Isolation Forest) to detect anomalies in system and application logs without sending data to external services.

## Features

- 📁 Parse various log formats (syslog, application logs, custom formats)
- 🤖 ML-powered anomaly detection using Isolation Forest
- 📊 Pattern recognition and log clustering
- 🚨 Configurable alerting for critical anomalies
- 💻 100% local - no data leaves your infrastructure

## Quick Start with UV (Recommended)

[UV](https://docs.astral.sh/uv/) is an extremely fast Python package manager and runner.

### Install UV
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Run Log Analyzer (No Install Required)
```bash
# Clone and run directly
git clone https://github.com/it-companies/ai-suite
cd ai-suite/01-log-analyzer

# Run with UV (auto-installs dependencies)
uv run log_analyzer.py --log-file /var/log/syslog
```

### Install as Package
```bash
# Install with UV
uv pip install -e .

# Or from PyPI (when published)
# uv pip install log-analyzer

# Run via entry point
log-analyzer --log-file /var/log/syslog
# or shortcut
la --log-file /var/log/syslog
```

## Traditional Installation

```bash
pip install -r requirements.txt
# or
pip install pandas numpy scikit-learn matplotlib
```

## Usage

### With UV (Recommended)
```bash
# Direct file execution with auto-dependencies
uv run --with pandas,numpy,scikit-learn,matplotlib log_analyzer.py --log-file /var/log/syslog

# Or using the project configuration
uv run log_analyzer.py --log-file /var/log/syslog
```

### Traditional
```bash
python log_analyzer.py --log-file /var/log/syslog --output anomalies.csv
```

### Available Commands
```bash
# Single analysis
uv run log_analyzer.py --log-file app.log --output anomalies.csv

# With custom contamination rate
uv run log_analyzer.py --log-file app.log --contamination 0.05

# Batch process multiple logs
uv run log_analyzer.py --log-file /var/log/*.log
```

## How It Works

1. **Log Parsing**: Uses regex patterns to extract structured data from unstructured logs
2. **Feature Extraction**: Converts log entries into numerical vectors (timestamp features, message length, keyword counts)
3. **Anomaly Detection**: Isolation Forest algorithm identifies outliers
4. **Reporting**: Exports anomalies with context for investigation

## Configuration

Edit `config.yaml` to customize:
- Log parsing patterns
- Anomaly sensitivity (contamination rate)
- Alert thresholds
- Output formats

## Example Output

```
[INFO] Processing /var/log/syslog...
[INFO] Parsed 15,420 log entries
[INFO] Detected 34 anomalies (0.22%)
[INFO] Results saved to: anomalies_2024-01-15.csv

Top Anomalies:
- 2024-01-15 03:42:11 ERROR Connection timeout from 192.168.1.45 (Score: -0.87)
- 2024-01-15 05:18:33 CRITICAL Disk usage 98% on /var (Score: -0.91)
```

## MSP Use Cases

- Monitor client infrastructure logs without data leaving your environment
- Early detection of security breaches (unusual login patterns)
- Identify system issues before they cause outages
- Compliance-friendly log analysis for regulated industries

## UV Workspace Integration

If using the full workspace:
```bash
# From root of repo
cd ai-suite

# Run any tool
uv run --package log-analyzer log-analyzer --log-file app.log

# Sync all workspace dependencies
uv sync

# Run with workspace environment
uv run log-analyzer --help
```
