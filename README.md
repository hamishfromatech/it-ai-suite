# 🏢 IT Companies AI Suite

A comprehensive collection of AI-powered tools for IT companies and MSPs. All tools run **100% locally** using Ollama with gemma3 - no data leaves your infrastructure.

## 🤖 Claude Code Plugin

This repository is a Claude Code project plugin. Claude Code automatically discovers the `skills/` directory and loads each app's `SKILL.md`, so you can invoke apps with natural language triggers.

### Slash commands

| Command | Purpose |
|---------|---------|
| `/it-suite` | List all 10 apps or show details for a specific app |
| `/it-run` | Run an app with arguments via `uv run` |
| `/it-config` | Inspect an app's `config.yaml` and validate prerequisites |

### Natural-language triggers

Because each app has a `SKILL.md` with trigger phrases, you can also ask Claude Code naturally:

- "analyze logs in `app.log`" → Log Analyzer
- "triage this ticket: user cannot connect to VPN" → Ticket Triage Chatbot
- "query the knowledge base for VPN reset steps" → KB RAG Chatbot
- "scan the network `192.168.1.0/24`" → Network Anomaly Monitor
- "run the AIOps dashboard" → AIOps Dashboard
- "check health for all clients" → Client Health Agent
- "scan for issues and remediate" → Proactive Remediation Agent
- "onboard new client Acme Corp on `10.0.0.0/24`" → Client Onboarding Scanner
- "correlate these alerts" → Alert Correlation Engine
- "run a HIPAA compliance audit for Test Hospital" → Compliance Audit Agent

## 📦 Apps Overview

| # | App | Purpose | AI Feature |
|---|-----|---------|------------|
| 1 | [Log Analyzer](#01-log-analyzer) | ML-powered log anomaly detection | Isolation Forest |
| 2 | [Ticket Triage Chatbot](#02-ticket-triage-chatbot) | IT ticket classification & routing | gemma3 LLM |
| 3 | [KB RAG Chatbot](#03-kb-rag-chatbot) | Knowledge base Q&A system | gemma3 + nomic-embed-text |
| 4 | [Network Anomaly Monitor](#04-network-anomaly-monitor) | Network scanning & anomaly detection | Isolation Forest |
| 5 | [AIOps Dashboard](#05-aiops-dashboard) | System metrics & AI insights | gemma3 LLM |
| 6 | [Client Health Agent](#06-client-health-agent) | Orchestrates all tools, health reports | gemma3 LLM |
| 7 | [Proactive Remediation](#07-proactive-remediation-agent) | Auto-detect & fix issues | gemma3 LLM |
| 8 | [Client Onboarding Scanner](#08-client-onboarding-scanner) | New client discovery & documentation | gemma3 LLM |
| 9 | [Alert Correlation Engine](#09-alert-correlation-engine) | Reduce alert fatigue, find root causes | gemma3 LLM |
| 10 | [Compliance Audit Agent](#10-compliance-audit-agent) | HIPAA/PCI-DSS/SOC2/GDPR compliance | gemma3 LLM |

## 🚀 Quick Start

### Step 1: Install Prerequisites

#### 1. Install Git
```bash
# Windows: Download from https://git-scm.com/download/win
# macOS (with Homebrew):
brew install git

# Linux (Ubuntu/Debian):
sudo apt install git
```

#### 2. Install Python 3.10+
```bash
# Windows: Download from https://www.python.org/downloads/
# macOS (with Homebrew):
brew install python@3.11

# Linux (Ubuntu/Debian):
sudo apt install python3.11
```

#### 3. Install UV (Python Package Manager)
```bash
# Windows (PowerShell):
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"

# macOS/Linux:
curl -LsSf https://astral.sh/uv/install.sh | sh
```

#### 4. Install Ollama (for AI features)
```bash
# Download from https://ollama.com
# Then pull the required models:
ollama pull gemma3
ollama pull nomic-embed-text  # For RAG chatbot
```

### Step 2: Clone the Repository

```bash
# Clone the repository
git clone https://github.com/hamishfromatech/it-ai-suite.git

# Navigate to the directory
cd it-ai-suite

# (Optional) Create a virtual environment
uv venv
```

### Step 3: Run Your First App

```bash
# Navigate to any app directory
cd 01-log-analyzer

# Run the app (UV will automatically install dependencies)
uv run log_analyzer.py --help

# Try analyzing a log file
uv run log_analyzer.py --log-file /var/log/syslog --output anomalies.csv
```

### Step 4: Try the AI-Powered Apps

```bash
# Ticket Triage (uses gemma3 LLM)
cd ../02-ticket-triage-chatbot
uv run ticket_triage.py --ticket "User cannot connect to VPN"

# Knowledge Base Chatbot (uses gemma3 + nomic-embed-text)
cd ../03-kb-rag-chatbot
mkdir docs
# Add your documents to docs/
uv run kb_chatbot.py --index --docs-dir ./docs
uv run kb_chatbot.py --query "How do I reset the VPN?"

# Compliance Audit
cd ../10-compliance-audit-agent
uv run compliance_audit.py --framework hipaa --client "Test Hospital"
```

## 📖 App Details

### 01-log-analyzer

🔍 **AI-Powered Log Analyzer** - Detect anomalies in system and application logs using machine learning.

```bash
cd 01-log-analyzer
uv run log_analyzer.py --log-file /var/log/syslog --output anomalies.csv
```

**Features:**
- Parse various log formats (syslog, Apache, JSON, custom)
- ML-powered anomaly detection (Isolation Forest)
- Pattern recognition and log clustering
- Export anomalies to CSV/JSON

---

### 02-ticket-triage-chatbot

🎫 **AI Ticket Triage Chatbot** - Automatically classify and prioritize IT support tickets.

```bash
cd 02-ticket-triage-chatbot
uv run ticket_triage.py --ticket "User cannot connect to VPN"
```

**Features:**
- Automatic categorization (Network, Security, Hardware, etc.)
- Priority detection (Critical/High/Medium/Low)
- Resolution suggestions
- Interactive mode for batch processing

---

### 03-kb-rag-chatbot

📚 **Knowledge Base RAG Chatbot** - Query your documentation using natural language.

```bash
cd 03-kb-rag-chatbot

# Index documents
uv run kb_chatbot.py --index --docs-dir ./docs

# Ask questions
uv run kb_chatbot.py --query "How do I reset the VPN gateway?"
```

**Features:**
- Index PDF, TXT, MD, DOCX files
- Semantic search with embeddings
- Multi-client knowledge bases
- 100% local (no external APIs)

---

### 04-network-anomaly-monitor

🌐 **Network Anomaly Monitor** - Detect unusual network activity and security threats.

```bash
cd 04-network-anomaly-monitor

# Create baseline
uv run network_monitor.py --target 192.168.1.0/24 --baseline

# Check for anomalies
uv run network_monitor.py --target 192.168.1.0/24 --check-anomalies
```

**Features:**
- Network scanning with nmap
- ML anomaly detection
- Baseline learning
- Rogue device detection

**Requires:** [nmap](https://nmap.org/download.html) installed

---

### 05-aiops-dashboard

📊 **AIOps Dashboard** - Monitor system metrics with AI-powered insights.

```bash
cd 05-aiops-dashboard

# Collect metrics
uv run aiops_dashboard.py --collect

# With AI analysis
uv run aiops_dashboard.py --collect --ai-insights
```

**Features:**
- CPU, Memory, Disk, Network metrics
- Anomaly detection on time-series
- AI-generated insights
- Trend forecasting

---

### 06-client-health-agent

🏥 **Client Health Agent** - Orchestrates all tools and generates consolidated health reports.

```bash
cd 06-client-health-agent

# Check all clients
uv run client_health_agent.py --all

# Check specific client
uv run client_health_agent.py --client acme --output json
```

**Features:**
- Runs all 5 original tools automatically
- Calculates weighted health scores (A+ to F)
- AI-powered executive summaries
- Multi-client support

---

### 07-proactive-remediation-agent

🔧 **Proactive Remediation Agent** - Detect and automatically fix common IT issues.

```bash
cd 07-proactive-remediation-agent

# Scan for issues
uv run proactive_remediation.py --scan

# Auto-remediate
uv run proactive_remediation.py --remediate

# Interactive mode (approve each action)
uv run proactive_remediation.py --interactive
```

**Features:**
- CPU/Memory/Disk monitoring
- Service health checks
- Auto-remediation scripts
- Human-in-the-loop approval
- Complete audit trail

---

### 08-client-onboarding-scanner

📋 **Client Onboarding Scanner** - Automated discovery and documentation for new clients.

```bash
cd 08-client-onboarding-scanner

# Scan client network
uv run onboarding_scanner.py --client "Acme Corp" --network 192.168.1.0/24
```

**Features:**
- Network device discovery
- Security posture assessment
- Quick wins identification
- Auto-generated documentation (MD, JSON, HTML)

**Requires:** [nmap](https://nmap.org/download.html) installed

---

### 09-alert-correlation-engine

🔔 **Alert Correlation Engine** - Reduce alert fatigue by correlating and prioritizing alerts.

```bash
cd 09-alert-correlation-engine

# Process alerts from file
uv run alert_correlation.py --input alerts.json --output results.json

# Run with demo data
uv run alert_correlation.py --demo
```

**Features:**
- Alert deduplication
- Correlation into incidents
- Business impact scoring
- AI root cause analysis
- Prioritized action suggestions

---

### 10-compliance-audit-agent

📋 **Compliance Audit Agent** - Automated compliance checking for multiple frameworks.

```bash
cd 10-compliance-audit-agent

# HIPAA audit
uv run compliance_audit.py --framework hipaa --client "Hospital"

# PCI-DSS audit
uv run compliance_audit.py --framework pci_dss --client "Retailer"

# SOC 2 audit
uv run compliance_audit.py --framework soc2 --client "SaaS Company"

# GDPR audit
uv run compliance_audit.py --framework gdpr --client "EU Client"
```

**Features:**
- HIPAA, PCI-DSS, SOC 2, GDPR frameworks
- Automated control verification
- Compliance scoring (0-100)
- AI-generated remediation plans
- Multi-format reports (MD, JSON, HTML)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                        MSP AI SUITE (10 Apps)                                │
├─────────────────────────────────────────────────────────────────────────────┤
│  LAYER 1: FOUNDATION TOOLS                                                  │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐                │
│  │ 01-log-analyzer │ │02-ticket-triage│ │03-kb-rag-chatbot│                │
│  │   (Anomaly)     │ │  (Classification)│ │    (RAG Q&A)    │                │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘                │
│  ┌─────────────────┐ ┌─────────────────┐                                   │
│  │04-network-monitor│ │05-aiops-dashboard│                                   │
│  │   (Scanning)     │ │   (Metrics)     │                                   │
│  └─────────────────┘ └─────────────────┘                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│  LAYER 2: ORCHESTRATION & AUTOMATION                                        │
│  ┌─────────────────┐ ┌─────────────────┐ ┌─────────────────┐                │
│  │06-health-agent   │ │07-remediation   │ │08-onboarding   │                │
│  │  (Orchestrator)  │ │  (Auto-Fix)    │ │  (Discovery)    │                │
│  └─────────────────┘ └─────────────────┘ └─────────────────┘                │
│  ┌─────────────────┐ ┌─────────────────┐                                   │
│  │09-alert-correlate│ │10-compliance   │                                   │
│  │  (Correlation)   │ │  (Audit)       │                                   │
│  └─────────────────┘ └─────────────────┘                                   │
├─────────────────────────────────────────────────────────────────────────────┤
│  AI ENGINE: Ollama + gemma3 (100% Local)                                    │
└─────────────────────────────────────────────────────────────────────────────┘
```

## 🔧 Configuration

Each app has a `config.yaml` file for customization:

```yaml
# Example: AI configuration
ai:
  model: "gemma3"
  temperature: 0.3
  enabled: true

# Example: Thresholds
thresholds:
  cpu_critical: 90
  memory_warning: 80
  disk_critical: 95
```

## 📊 Use Cases

### Morning Health Check Workflow

```bash
# 1. Run health check for all clients
cd 06-client-health-agent
uv run client_health_agent.py --all --output json

# 2. Review alerts
cd ../09-alert-correlation-engine
uv run alert_correlation.py --input alerts.json

# 3. Check compliance status
cd ../10-compliance-audit-agent
uv run compliance_audit.py --framework hipaa --client "Hospital"
```

### New Client Onboarding Workflow

```bash
# 1. Scan client network
cd 08-client-onboarding-scanner
uv run onboarding_scanner.py --client "NewClient" --network 10.0.0.0/24

# 2. Set up monitoring baseline
cd ../04-network-anomaly-monitor
uv run network_monitor.py --target 10.0.0.0/24 --baseline

# 3. Create initial compliance audit
cd ../10-compliance-audit-agent
uv run compliance_audit.py --framework soc2 --client "NewClient"
```

### Incident Response Workflow

```bash
# 1. Correlate alerts
cd 09-alert-correlation-engine
uv run alert_correlation.py --input incident_alerts.json

# 2. Check for remediation options
cd ../07-proactive-remediation-agent
uv run proactive_remediation.py --scan

# 3. Query knowledge base
cd ../03-kb-rag-chatbot
uv run kb_chatbot.py --query "How to resolve this issue?"
```

## 🔒 Privacy & Security

- **100% Local**: All processing happens on your infrastructure
- **No Cloud APIs**: Uses local Ollama with gemma3
- **No Data Egress**: Your logs, tickets, and data never leave your network
- **Air-Gapped Compatible**: Works in isolated environments

## 📋 Requirements

| Component | Requirement |
|-----------|-------------|
| Python | 3.10+ |
| Ollama | Latest |
| Model | gemma3 (4-8GB RAM) |
| Embedding | nomic-embed-text (for RAG) |
| Optional | nmap (for network scanning) |

## 🛠️ Development

### Project Structure

```
it-companies/
├── pyproject.toml          # Workspace configuration
├── walkthrough.md          # This file
├── 01-log-analyzer/
│   ├── log_analyzer.py
│   ├── config.yaml
│   ├── pyproject.toml
│   └── README.md
├── 02-ticket-triage-chatbot/
│   └── ...
├── ... (apps 3-9)
└── 10-compliance-audit-agent/
    └── ...
```

### Adding a New App

1. Create directory: `XX-app-name/`
2. Add `pyproject.toml` with dependencies
3. Create main script: `app_name.py`
4. Add `config.yaml` for configuration
5. Create `README.md` with usage
6. Update root `pyproject.toml` workspace

## 🤖 Using with AI Agents (Claude Code, OpenAI Codex, etc.)

These apps are designed to work seamlessly with AI coding assistants. Here's how to use them:

### What Are AI Agents?

AI agents like **Claude Code**, **OpenAI Codex**, **GitHub Copilot**, and **Cursor** can understand natural language and execute commands. They can:
- Run these apps for you automatically
- Analyze results and provide insights
- Chain multiple apps together
- Create reports and documentation

### Quick Start with AI Agents

Just tell your AI agent what you want to do in plain English:

```
You: "Analyze the logs in /var/log/syslog for anomalies"

AI Agent will:
1. Navigate to 01-log-analyzer
2. Run: uv run log_analyzer.py --log-file /var/log/syslog
3. Show you the results
```

### Example Prompts for AI Agents

#### For Log Analysis
```
"Analyze the log file at /var/log/syslog and tell me if there are any anomalies"
"Check the Apache logs for any security issues"
"Find all ERROR messages in app.log and summarize them"
```

#### For Ticket Triage
```
"Classify this IT ticket: 'User cannot connect to VPN, getting error 691'"
"Help me prioritize these 5 support tickets"
"What category should this ticket be: [paste ticket text]"
```

#### For Knowledge Base Queries
```
"Index all PDFs in the docs folder and answer questions about VPN setup"
"Search the knowledge base for password reset procedures"
"What does our documentation say about firewall configuration?"
```

#### For Health Checks
```
"Run a health check on all clients and summarize the results"
"Check the system metrics and tell me if anything is wrong"
"Generate a health report for client Acme Corp"
```

#### For Compliance Audits
```
"Run a HIPAA compliance audit for our hospital client"
"Check if we're PCI-DSS compliant and list any issues"
"Generate a SOC 2 compliance report"
```

#### For Alert Correlation
```
"Correlate these 50 alerts and find the root cause"
"Reduce these alerts to incidents and prioritize them"
"What's causing all these timeout errors?"
```

### Step-by-Step: Using Claude Code

1. **Open Claude Code** in your terminal or IDE
2. **Navigate to the project**:
   ```
   cd /path/to/it-ai-suite
   ```
3. **Ask Claude to run an app**:
   ```
   "Please run the log analyzer on /var/log/syslog and explain the results"
   ```
4. **Claude will**:
   - Navigate to the correct directory
   - Run the command
   - Parse the output
   - Explain what it means

### Step-by-Step: Using with Cursor

1. **Open Cursor** and load the project folder
2. **Open the AI chat** (Cmd+L or Ctrl+L)
3. **Type a natural language request**:
   ```
   "Run a compliance audit for HIPAA on client 'General Hospital' 
    and create a summary of the findings"
   ```
4. **Cursor will**:
   - Find the compliance audit app
   - Run the audit
   - Parse the JSON output
   - Create a summary

### Step-by-Step: Using with GitHub Copilot

1. **Open VS Code** with Copilot installed
2. **Open the Copilot Chat** panel
3. **Type your request**:
   ```
   @workspace Check the health of all systems and report any issues
   ```
4. **Copilot will**:
   - Understand the workspace structure
   - Find the health agent
   - Execute and report

### Creating Custom Workflows

You can ask AI agents to chain multiple apps together:

```
"Run a complete health check:
1. Analyze logs for anomalies
2. Check system metrics
3. Correlate any alerts
4. Generate a summary report"
```

The AI agent will:
1. Run `01-log-analyzer` on your logs
2. Run `05-aiops-dashboard` for metrics
3. Run `09-alert-correlation-engine` on alerts
4. Combine results into a report

### Tips for Best Results

1. **Be specific about file paths**:
   ```
   Good: "Analyze /var/log/nginx/error.log"
   Bad: "Analyze the error log"
   ```

2. **Specify output format**:
   ```
   "Run the compliance audit and output as JSON"
   "Generate a markdown report"
   ```

3. **Ask for explanations**:
   ```
   "Run the health check and explain what each score means"
   ```

4. **Request follow-up actions**:
   ```
   "After analyzing the logs, suggest remediation steps"
   ```

### Method 1: Natural Language Prompts

Simply describe what you want to do, and the AI agent can invoke the appropriate app:

```
# Log Analysis
"Analyze the logs in /var/log/syslog for anomalies"
→ Agent runs: cd 01-log-analyzer && uv run log_analyzer.py --log-file /var/log/syslog

# Ticket Triage
"Classify this IT ticket: 'User cannot connect to VPN, error 691'"
→ Agent runs: cd 02-ticket-triage-chatbot && uv run ticket_triage.py --ticket "..."

# Knowledge Base Query
"Search the knowledge base for VPN reset instructions"
→ Agent runs: cd 03-kb-rag-chatbot && uv run kb_chatbot.py --query "..."

# Health Check
"Run a health check on all clients"
→ Agent runs: cd 06-client-health-agent && uv run client_health_agent.py --all

# Compliance Audit
"Run a HIPAA compliance audit for Acme Hospital"
→ Agent runs: cd 10-compliance-audit-agent && uv run compliance_audit.py --framework hipaa --client "Acme Hospital"
```

### Method 2: Function Calling (OpenAI/Anthropic API)

Define tools for each app and let the AI invoke them:

```python
# Example: Define tools for OpenAI function calling
tools = [
    {
        "type": "function",
        "function": {
            "name": "analyze_logs",
            "description": "Analyze log files for anomalies using ML",
            "parameters": {
                "type": "object",
                "properties": {
                    "log_file": {
                        "type": "string",
                        "description": "Path to log file"
                    },
                    "output": {
                        "type": "string",
                        "description": "Output CSV file path"
                    }
                },
                "required": ["log_file"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "triage_ticket",
            "description": "Classify and prioritize an IT support ticket",
            "parameters": {
                "type": "object",
                "properties": {
                    "ticket": {
                        "type": "string",
                        "description": "Ticket description text"
                    }
                },
                "required": ["ticket"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "query_knowledge_base",
            "description": "Search the knowledge base for information",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "Question to ask"
                    }
                },
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_health_check",
            "description": "Run a health check on client systems",
            "parameters": {
                "type": "object",
                "properties": {
                    "client": {
                        "type": "string",
                        "description": "Client ID (optional, defaults to all)"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "scan_issues",
            "description": "Scan for system issues (CPU, memory, disk, services)",
            "parameters": {
                "type": "object",
                "properties": {
                    "remediate": {
                        "type": "boolean",
                        "description": "Whether to auto-remediate issues"
                    }
                }
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "correlate_alerts",
            "description": "Correlate and prioritize alerts, find root causes",
            "parameters": {
                "type": "object",
                "properties": {
                    "alerts_file": {
                        "type": "string",
                        "description": "JSON file containing alerts"
                    }
                },
                "required": ["alerts_file"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_compliance_audit",
            "description": "Run a compliance audit (HIPAA, PCI-DSS, SOC2, GDPR)",
            "parameters": {
                "type": "object",
                "properties": {
                    "framework": {
                        "type": "string",
                        "enum": ["hipaa", "pci_dss", "soc2", "gdpr"],
                        "description": "Compliance framework"
                    },
                    "client": {
                        "type": "string",
                        "description": "Client name"
                    }
                },
                "required": ["framework", "client"]
            }
        }
    }
]

# Tool implementation
def analyze_logs(log_file: str, output: str = None):
    import subprocess
    cmd = ["uv", "run", "log_analyzer.py", "--log-file", log_file]
    if output:
        cmd.extend(["--output", output])
    result = subprocess.run(cmd, capture_output=True, text=True, cwd="01-log-analyzer")
    return result.stdout

def triage_ticket(ticket: str):
    import subprocess
    result = subprocess.run(
        ["uv", "run", "ticket_triage.py", "--ticket", ticket],
        capture_output=True, text=True, cwd="02-ticket-triage-chatbot"
    )
    return result.stdout

# ... implement other tools similarly
```

### Method 3: MCP (Model Context Protocol) Server

Create an MCP server to expose all apps as tools:

```python
# mcp_server.py
from mcp.server import Server
from mcp.types import Tool, TextContent
import subprocess

app = Server("it-companies-suite")

@app.list_tools()
async def list_tools():
    return [
        Tool(
            name="analyze_logs",
            description="Analyze log files for anomalies",
            inputSchema={
                "type": "object",
                "properties": {
                    "log_file": {"type": "string"}
                },
                "required": ["log_file"]
            }
        ),
        Tool(
            name="triage_ticket",
            description="Classify and prioritize IT tickets",
            inputSchema={
                "type": "object",
                "properties": {
                    "ticket": {"type": "string"}
                },
                "required": ["ticket"]
            }
        ),
        # ... add all 10 apps as tools
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict):
    if name == "analyze_logs":
        result = subprocess.run(
            ["uv", "run", "log_analyzer.py", "--log-file", arguments["log_file"]],
            capture_output=True, text=True, cwd="01-log-analyzer"
        )
        return [TextContent(type="text", text=result.stdout)]
    # ... handle other tools

async def main():
    async with app.run():
        await app.wait_for_shutdown()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
```

### Method 4: CLAUDE.md for Claude Code

Create a `CLAUDE.md` file in the project root to help Claude Code understand the tools:

```markdown
# IT Companies AI Suite - Tool Reference

## Available Tools

### 1. Log Analyzer
- **Command**: `cd 01-log-analyzer && uv run log_analyzer.py --log-file <path>`
- **Purpose**: Detect anomalies in log files
- **Output**: Anomaly report in JSON/CSV

### 2. Ticket Triage
- **Command**: `cd 02-ticket-triage-chatbot && uv run ticket_triage.py --ticket "<text>"`
- **Purpose**: Classify and prioritize IT tickets
- **Output**: Category, priority, suggested actions

### 3. KB RAG Chatbot
- **Command**: `cd 03-kb-rag-chatbot && uv run kb_chatbot.py --query "<question>"`
- **Purpose**: Query knowledge base
- **Output**: Answer with sources

### 4. Network Monitor
- **Command**: `cd 04-network-anomaly-monitor && uv run network_monitor.py --target <network>`
- **Purpose**: Scan network for anomalies
- **Output**: Device list, anomalies

### 5. AIOps Dashboard
- **Command**: `cd 05-aiops-dashboard && uv run aiops_dashboard.py --collect`
- **Purpose**: Collect system metrics
- **Output**: CPU, memory, disk stats

### 6. Client Health Agent
- **Command**: `cd 06-client-health-agent && uv run client_health_agent.py --all`
- **Purpose**: Run comprehensive health check
- **Output**: Health score, recommendations

### 7. Proactive Remediation
- **Command**: `cd 07-proactive-remediation-agent && uv run proactive_remediation.py --scan`
- **Purpose**: Detect and fix issues
- **Output**: Issues found, remediation actions

### 8. Client Onboarding
- **Command**: `cd 08-client-onboarding-scanner && uv run onboarding_scanner.py --client <name> --network <cidr>`
- **Purpose**: Scan and document new client
- **Output**: Asset inventory, security assessment

### 9. Alert Correlation
- **Command**: `cd 09-alert-correlation-engine && uv run alert_correlation.py --input <file>`
- **Purpose**: Correlate alerts into incidents
- **Output**: Incidents, root causes, priorities

### 10. Compliance Audit
- **Command**: `cd 10-compliance-audit-agent && uv run compliance_audit.py --framework <name> --client <name>`
- **Purpose**: Run compliance audit
- **Output**: Compliance score, findings, remediation plan
```

### Example Agent Workflows

#### Morning Health Check (Automated)

```
User: "Run the morning health check for all clients"

Agent:
1. Runs client_health_agent.py --all
2. Reviews health scores
3. If issues found, runs proactive_remediation.py --scan
4. Generates summary report
5. Alerts on critical issues
```

#### Incident Investigation

```
User: "Investigate why the web server is slow"

Agent:
1. Runs aiops_dashboard.py --collect (check metrics)
2. Runs log_analyzer.py --log-file /var/log/nginx/error.log
3. Runs alert_correlation.py with recent alerts
4. Queries kb_chatbot.py for troubleshooting steps
5. Provides consolidated diagnosis and recommendations
```

#### New Client Onboarding

```
User: "Onboard new client Acme Corp, network 10.0.0.0/24"

Agent:
1. Runs onboarding_scanner.py --client "Acme Corp" --network 10.0.0.0/24
2. Runs compliance_audit.py --framework soc2 --client "Acme Corp"
3. Creates baseline with network_monitor.py --target 10.0.0.0/24 --baseline
4. Generates documentation package
5. Sets up monitoring in client_health_agent
```

### Tips for AI Agents

1. **Always check prerequisites**: Ensure Ollama is running and models are pulled
2. **Use absolute paths**: When specifying file paths, use full paths
3. **Handle errors gracefully**: Apps return non-zero exit codes on failure
4. **Parse JSON output**: Use `--output json` flags when available for structured data
5. **Combine tools**: Chain multiple apps together for comprehensive workflows
6. **Respect rate limits**: Some apps use LLM inference, allow time between calls

## 📝 License

Dual-licensed by The A-Tech Corporation PTY LTD:

- **MIT + No Claude License (MITNC-1.0)** — free for individuals, solo founders, and businesses with less than USD $10M in total annual revenue. MIT-style permissive terms for everyone except **Anthropic, PBC** and its affiliates, who receive no license or rights of any kind — including no training, evaluation, or distillation. See [MITNC-1.0](https://github.com/the-shop/mitnc).
- **The A-Tech Corporation License** required for organizations with USD $10M or more in annual revenue deploying IT Companies AI Suite across departments and users. Contact [The A-Tech Corporation](https://theatechcorporation.com).

See [LICENSE](LICENSE) for full terms.


## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📞 Support

- **Website**: [theatechcorporation.com](https://theatechcorporation.com)
- **Issues**: [GitHub Issues](https://github.com/hamishfromatech/it-ai-suite/issues)
- **Discussions**: [GitHub Discussions](https://github.com/hamishfromatech/it-ai-suite/discussions)
- **Documentation**: See individual app READMEs

## ☕ Support Development

If this project helps your business, consider supporting development:

[![Buy Me A Coffee](https://img.shields.io/badge/Buy%20Me%20A%20Coffee-support-yellow)](https://buymeacoffee.com/hamishfromatech)

---

**Built with ❤️ by [The A-Tech Corporation PTY LTD](https://theatechcorporation.com)**