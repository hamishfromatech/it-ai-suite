# 🎫 AI Ticket Triage Chatbot

A local AI-powered ticket classification and triage system for IT helpdesks. Categorizes incoming support tickets, assigns priority, extracts key information, and suggests resolution steps - all using local LLMs.

## Features

- 🏷️ **Automatic Categorization** - Assigns tickets to categories (Network, Security, Hardware, Software, etc.)
- ⚡ **Priority Detection** - Identifies Critical/High/Medium/Low priority
- 📋 **Information Extraction** - Pulls out user, system, and issue details
- 💡 **Resolution Suggestions** - Provides AI-generated troubleshooting steps
- 🌐 **100% Local** - Runs entirely on your infrastructure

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
# Install Ollama first
ollama pull gemma3  # or llama3.1, mistral, etc.

# Clone and navigate
git clone https://github.com/it-companies/ai-suite
cd ai-suite/02-ticket-triage-chatbot

# Run with UV (auto-installs ollama package)
uv run ticket_triage.py --ticket "User cannot connect to VPN"
```

### Install as Package
```bash
uv pip install -e .

# Run via entry point
ticket-triage --ticket "Printer not responding"
# or shortcut
tt --interactive
```

## Prerequisites

1. Install Ollama: https://ollama.com
2. Pull a model: `ollama pull gemma3` (or `llama3.1`, `mistral`, etc.)

## Usage

### With UV (Recommended)
```bash
# Analyze a single ticket
uv run ticket_triage.py --ticket "User cannot access shared drive, getting 'access denied' error"

# Interactive mode
uv run ticket_triage.py --interactive

# Process ticket from file
uv run ticket_triage.py --file ticket.txt
```

### Traditional Python
```bash
pip install -r requirements.txt
python ticket_triage.py --ticket "User cannot connect to VPN"
```

### Python API
```python
from ticket_triage import TicketTriager

triage = TicketTriager()
result = triage.analyze_ticket("VPN connection keeps dropping after update")
print(result['category'])  # 'Network'
print(result['priority'])  # 'High'
print(result['suggested_actions'])
```

## Example Output

```json
{
  "category": "Network",
  "subcategory": "VPN Issues",
  "priority": "High",
  "affected_user": "Not specified",
  "affected_systems": ["VPN Gateway"],
  "key_issue": "VPN connection dropping intermittently after update",
  "urgency_indicators": ["productivity impact", "multiple users may be affected"],
  "suggested_actions": [
    "Check VPN client version compatibility",
    "Verify VPN gateway logs for errors",
    "Review recent update release notes",
    "Test VPN connection from different networks"
  ],
  "est_resolution_time": "30-60 minutes"
}
```

## Configuration

Edit `config.yaml` to customize:
- Ollama model selection
- Category definitions
- Priority rules
- Response templates

## MSP Use Cases

- **Helpdesk Automation** - Route tickets to appropriate L1/L2/L3 technicians
- **SLA Compliance** - Automatically flag tickets approaching SLA breach
- **Reporting** - Track ticket categories and resolution times
- **Client Insights** - Identify recurring issues across client base

## Supported Categories

- Network (VPN, WiFi, Connectivity, DNS)
- Security (Malware, Phishing, Access Control)
- Hardware (Laptop, Printer, Monitor, Peripheral)
- Software (OS, Application, Licensing)
- Email (Outlook, Exchange, Gmail)
- Account Management (Password, MFA, Provisioning)
- Infrastructure (Server, Database, Backup)

## Model Recommendations

| Model | Speed | Quality | Memory |
|-------|-------|---------|--------|
| gemma3 | ★★★★★ | ★★★★☆ | 4-8GB |
| llama3.1 | ★★★★☆ | ★★★★★ | 8GB |
| mistral | ★★★★☆ | ★★★★☆ | 8GB |
| phi4 | ★★★★★ | ★★★☆☆ | 4GB |

## Performance Notes

- First request may be slower (model loading)
- Subsequent requests use cached model
- ~500-2000ms response time on modern CPU
- GPU acceleration available if Ollama configured for GPU
