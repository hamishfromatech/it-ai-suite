---
description: List IT Companies AI Suite apps or show details for a specific app
argument-hint: [app-name-or-number]
allowed-tools: Read
---

# /it-suite

Help the user navigate the IT Companies AI Suite.

## If no app is provided

Read @README.md and produce a grouped summary of all 10 apps in the suite:

| # | App | Purpose | Example Command |
|---|-----|---------|-----------------|
| 01 | Log Analyzer | ML-powered log anomaly detection | `uv run 01-log-analyzer/log_analyzer.py --log-file app.log` |
| 02 | Ticket Triage Chatbot | AI ticket classification & routing | `uv run 02-ticket-triage-chatbot/ticket_triage.py --ticket "..."` |
| 03 | KB RAG Chatbot | Knowledge base Q&A with semantic search | `uv run 03-kb-rag-chatbot/kb_chatbot.py --query "..."` |
| 04 | Network Anomaly Monitor | Network scanning & anomaly detection | `uv run 04-network-anomaly-monitor/network_monitor.py --target 192.168.1.0/24` |
| 05 | AIOps Dashboard | System metrics & AI insights | `uv run 05-aiops-dashboard/aiops_dashboard.py --collect` |
| 06 | Client Health Agent | Orchestrates tools & health reports | `uv run 06-client-health-agent/client_health_agent.py --all` |
| 07 | Proactive Remediation Agent | Auto-detect & fix common IT issues | `uv run 07-proactive-remediation-agent/proactive_remediation.py --scan` |
| 08 | Client Onboarding Scanner | New client discovery & documentation | `uv run 08-client-onboarding-scanner/onboarding_scanner.py --client "..."` |
| 09 | Alert Correlation Engine | Reduce alert fatigue & find root causes | `uv run 09-alert-correlation-engine/alert_correlation.py --input alerts.json` |
| 10 | Compliance Audit Agent | HIPAA/PCI-DSS/SOC2/GDPR audits | `uv run 10-compliance-audit-agent/compliance_audit.py --framework hipaa` |

Also mention the prerequisites:
- Python 3.10+
- [UV](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com) with `gemma3` (and `nomic-embed-text` for the KB RAG Chatbot)
- [nmap](https://nmap.org/download.html) for network scanning apps (04, 08)

## If an app is provided ($1)

Normalize the input to one of:
- Number: `01`, `1`, `02`, `2`, ..., `10`
- Alias: `log-analyzer`, `ticket-triage`, `kb-chatbot`, `network-monitor`, `aiops-dashboard`, `health-agent`, `remediation`, `onboarding`, `alert-correlation`, `compliance`

Read the matching app's README (`0N-<app>/README.md`) and summarize:
- Purpose and key features
- Installation/running commands
- Configuration notes
- Prerequisites

If the input does not match any app, list all apps and ask the user to pick one.
