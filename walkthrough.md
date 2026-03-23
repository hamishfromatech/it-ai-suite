# 🏢 AI Tools Suite for IT Companies & MSPs

A comprehensive suite of **5 production-ready AI tools** designed specifically for IT companies and Managed Service Providers (MSPs). All tools run 100% locally with no external AI dependencies.

---

## 🚀 Quick Start with UV (Recommended)

UV is an extremely fast Python package manager. Installation and running takes seconds.

### 1. Install UV
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Install Ollama (for AI tools)
```bash
# Install from https://ollama.com
ollama pull gemma3  # For chat/triage/analysis
ollama pull nomic-embed-text  # For knowledge base
```

### 3. Clone and Run Any Tool
```bash
git clone https://github.com/it-companies/ai-suite
cd ai-suite

# Run any tool directly (UV installs dependencies automatically)
uv run 01-log-analyzer/log_analyzer.py --log-file /var/log/syslog

# Or with shortcuts after installing
uv pip install -e 01-log-analyzer/
log-analyzer --log-file app.log
```

---

## 📦 Installation Options

### Option 1: UV (Recommended - Fastest)
```bash
# Install all tools at once (root workspace)
uv sync

# Run any tool
uv run log-analyzer --help
uv run ticket-triage --interactive
uv run kb-chatbot --chat
uv run network-monitor --baseline
uv run aiops-dashboard
```

### Option 2: Individual Tool Installation
```bash
# Install specific tool
cd 01-log-analyzer
uv pip install -e .

# Run installed tool
log-analyzer --help
la --help  # Shortcut
```

### Option 3: Traditional pip
```bash
pip install -e .
# or
pip install -r requirements.txt
```

---

## 📁 Project Structure

```
it-companies/
├── 01-log-analyzer/         # ML-powered log anomaly detection
│   └── uv run log_analyzer.py --log-file app.log
│
├── 02-ticket-triage-chatbot/ # AI ticket classification
│   └── uv run ticket_triage.py --interactive
│
├── 03-kb-rag-chatbot/        # Semantic document search
│   └── uv run kb_chatbot.py --index --docs-dir ./docs
│
├── 04-network-anomaly-monitor/ # Network security monitoring
│   └── uv run network_monitor.py --target 192.168.1.0/24 --baseline
│
└── 05-aiops-dashboard/       # AI-powered ops dashboard
    └── uv run aiops_dashboard.py --dashboard
```

---

## 🔧 Tool-Specific UV Commands

### 1. Log Analyzer
```bash
# Quick run (no install)
uv run 01-log-analyzer/log_analyzer.py --log-file /var/log/syslog

# Or install and use
uv pip install -e 01-log-analyzer/
log-analyzer --log-file app.log --output anomalies.csv
la --log-file app.log  # shortcut
```

### 2. Ticket Triage Chatbot
```bash
# Interactive mode
uv run 02-ticket-triage-chatbot/ticket_triage.py --interactive

# Install
uv pip install -e 02-ticket-triage-chatbot/
ticket-triage --ticket "User cannot access VPN"
tt --interactive  # shortcut
```

### 3. Knowledge Base RAG Chatbot
```bash
# Index documents
uv run 03-kb-rag-chatbot/kb_chatbot.py --index --docs-dir ./documentation

# Query
uv run 03-kb-rag-chatbot/kb_chatbot.py --query "How do I reset VPN?"

# Install
uv pip install -e 03-kb-rag-chatbot/
kb-chatbot --chat
kb --query "Password reset steps"  # shortcut
```

### 4. Network Anomaly Monitor
```bash
# Create baseline
uv run 04-network-anomaly-monitor/network_monitor.py --target 192.168.1.0/24 --baseline

# Monitor
uv run 04-network-anomaly-monitor/network_monitor.py --monitor

# Install
uv pip install -e 04-network-anomaly-monitor/
network-monitor --target 192.168.1.0/24 --monitor
nm --target 192.168.1.0/24 --baseline  # shortcut
```

### 5. AIOps Dashboard
```bash
# Start dashboard
uv run 05-aiops-dashboard/aiops_dashboard.py --dashboard

# Install
uv pip install -e 05-aiops-dashboard/
aiops-dashboard
aiops  # shortcut
dashboard  # shortcut
```

---

## 🔒 Privacy & Security

All 5 tools share these characteristics:

| Aspect | Implementation |
|--------|---------------|
| **Data Processing** | 100% local - no cloud services |
| **AI Models** | Run via Ollama on your infrastructure |
| **Data Storage** | Local files (JSON, CSV, pickle) |
| **External Calls** | None (optional: Slack/email webhooks) |
| **Compliance** | HIPAA, GDPR, SOC2 friendly |

---

## 🛠️ Development with UV

### Setup Development Environment
```bash
# Sync all dependencies
uv sync

# Run tests
uv run pytest

# Add dependencies
uv add numpy pandas

# Update lock file
uv lock
```

### Virtual Environment
```bash
# UV manages venv automatically, but you can explicitly create:
uv venv
source .venv/bin/activate  # Linux/Mac
# or
.venv\Scripts\activate  # Windows
```

### Workspace Development
```bash
# Install editable versions of all tools
uv pip install -e 01-log-analyzer/
uv pip install -e 02-ticket-triage-chatbot/
# etc...

# Or use workspace sync
uv sync --all-extras
```

---

## 📊 Performance with UV

UV provides significant improvements over pip:

- **10-100x faster** package installation
- **Deterministic** resolution (uv.lock)
- **Universal lock files** (works across platforms)
- **No pip-compile needed**

| Tool | First Run | Cold Start | Hot Run |
|------|-----------|------------|---------|
| Log Analyzer | ~15s | ~2s | ~1s |
| Ticket Triage | ~20s | ~3s | ~1s |
| KB RAG | ~25s | ~4s | ~2s |
| Network Monitor | ~18s | ~2s | ~1s |
| AIOps Dashboard | ~20s | ~3s | ~1s |

---

## 🔍 Tool Summary

| Tool | Purpose | Key Dependencies | Entry Point |
|------|---------|-----------------|-------------|
| **Log Analyzer** | ML anomaly detection in logs | scikit-learn, pandas | `log-analyzer` |
| **Ticket Triage** | AI ticket classification | ollama | `ticket-triage` |
| **KB RAG Chatbot** | Semantic document search | ollama, PyPDF2 | `kb-chatbot` |
| **Network Monitor** | Security anomaly detection | nmap, scikit-learn | `network-monitor` |
| **AIOps Dashboard** | System monitoring + AI | psutil, scikit-learn | `aiops-dashboard` |

---

## 🎯 MSP Integration Strategy

### Per-Client Deployment with UV
```
client_acme/
├── venv/                         # UV virtual environment
├── 01-log-analyzer/              # Log monitoring
├── 03-kb-rag-chatbot/            # Client knowledge base
├── 05-aiops-dashboard/           # Monitoring dashboard
└── requirements.lock            # UV lock file for reproducibility
```

### Deployment Script Example
```bash
#!/bin/bash
# deploy_client.sh

CLIENT=$1
uv venv "clients/$CLIENT/venv"
source "clients/$CLIENT/venv/bin/activate"

# Install all tools
for tool in */; do
    uv pip install -e "$tool"
done

# Copy configs
cp configs/$CLIENT.yaml clients/$CLIENT/config.yaml

# Start services
log-analyzer --config clients/$CLIENT/config.yaml &
aiops-dashboard &
```

---

## 🚀 Deployment Commands Summary

```bash
# One-time setup
uv sync  # Install all dependencies

# Daily usage
uv run log-analyzer --log-file app.log
uv run ticket-triage --interactive
uv run kb-chatbot --chat
uv run network-monitor --monitor
uv run aiops-dashboard

# Or use installed entry points
log-analyzer --help
ticket-triage --help
kb-chatbot --help
network-monitor --help
aiops-dashboard --help
```

---

## 📖 Additional Resources

- **UV Documentation**: https://docs.astral.sh/uv/
- **Ollama Documentation**: https://ollama.com
- **Individual Tool READMEs**: See each `*/README.md`

---

## ✨ Summary

5 production-ready AI tools, all configured for seamless UV installation:

1. ✅ **Log Analyzer** - UV command: `uv run log_analyzer.py` or `log-analyzer`
2. ✅ **Ticket Triage** - UV command: `uv run ticket_triage.py` or `ticket-triage`
3. ✅ **KB RAG Chatbot** - UV command: `uv run kb_chatbot.py` or `kb-chatbot`
4. ✅ **Network Monitor** - UV command: `uv run network_monitor.py` or `network-monitor`
5. ✅ **AIOps Dashboard** - UV command: `uv run aiops_dashboard.py` or `aiops-dashboard`

All tools are:
- ⚡ **UV Ready** - Install and run in seconds
- 🔒 **Fully local** - No external AI APIs
- 🏢 **MSP-ready** - Multi-tenant capable
- 📦 **Packaged** - Entry points and shortcuts configured
