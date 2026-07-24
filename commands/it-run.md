---
description: Run an IT Companies AI Suite app with arguments
argument-hint: [app-name-or-number] [app-args...]
allowed-tools: Read, Bash(uv:*)
---

# /it-run

Run one of the IT Companies AI Suite apps using `uv run`.

## Steps

1. **Map the first argument ($1) to an app directory and script.**

Supported aliases:

| Alias(es) | App # | Directory | Main script |
|-----------|-------|-----------|-------------|
| `log-analyzer`, `logs`, `01`, `1` | 01 | `01-log-analyzer` | `log_analyzer.py` |
| `ticket-triage`, `triage`, `02`, `2` | 02 | `02-ticket-triage-chatbot` | `ticket_triage.py` |
| `kb-chatbot`, `kb`, `03`, `3` | 03 | `03-kb-rag-chatbot` | `kb_chatbot.py` |
| `network-monitor`, `network`, `04`, `4` | 04 | `04-network-anomaly-monitor` | `network_monitor.py` |
| `aiops-dashboard`, `aiops`, `dashboard`, `05`, `5` | 05 | `05-aiops-dashboard` | `aiops_dashboard.py` |
| `client-health-agent`, `health-agent`, `health`, `06`, `6` | 06 | `06-client-health-agent` | `client_health_agent.py` |
| `proactive-remediation`, `remediation`, `07`, `7` | 07 | `07-proactive-remediation-agent` | `proactive_remediation.py` |
| `client-onboarding-scanner`, `onboarding-scanner`, `onboarding`, `08`, `8` | 08 | `08-client-onboarding-scanner` | `onboarding_scanner.py` |
| `alert-correlation`, `alert-engine`, `alerts`, `09`, `9` | 09 | `09-alert-correlation-engine` | `alert_correlation.py` |
| `compliance-audit`, `compliance`, `10` | 10 | `10-compliance-audit-agent` | `compliance_audit.py` |

2. **Collect remaining arguments (`$2`, `$3`, ... or `$ARGUMENTS`)** and pass them to the script.

3. **Run the app** with:

!`uv run <dir>/<script> <remaining-args>`

For example:
- `/it-run log-analyzer --log-file app.log --output anomalies.csv`
- `/it-run 2 --ticket "User cannot connect to VPN"`
- `/it-run kb-chatbot --query "How do I reset the VPN gateway?"`

## Safety

- Do not auto-approve destructive actions (`--remediate`, `--delete`, etc.) without confirming with the user.
- For apps that require nmap (04, 08), warn if `nmap` is not on PATH before scanning.
- For apps that require Ollama (02, 03, 05, 06, 07, 08, 09, 10), warn if Ollama is not running or the required model is missing.

## If the app name is missing or unknown

List the 10 apps with their aliases and ask the user to specify one.
