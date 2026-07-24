---
name: Ticket Triage Chatbot
description: This skill should be used when the user asks to "triage a ticket", "classify a support ticket", "prioritize an IT ticket", "run ticket triage", or mentions ticket classification, helpdesk triage, support routing, or IT ticket analysis.
version: 1.0.0
---

# Ticket Triage Chatbot

Classify and prioritize IT support tickets using a local LLM (gemma3 via Ollama).

## Capabilities

- Automatic categorization (Network, Security, Hardware, Software, etc.)
- Priority detection (Critical/High/Medium/Low)
- Information extraction (user, system, issue)
- Suggested resolution steps

## Process

1. Provide a ticket text or file.
2. Run the triage chatbot.
3. Review category, priority, and suggested actions.

## Quick Start

```bash
uv run 02-ticket-triage-chatbot/ticket_triage.py --ticket "User cannot connect to VPN"
```

## Dependencies

- Ollama with `gemma3` model
- `ollama` Python package
