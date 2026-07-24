---
name: Proactive Remediation Agent
description: This skill should be used when the user asks to "scan for issues", "remediate problems", "fix it issues automatically", "run proactive remediation", or mentions auto-remediation, service health checks, system cleanup, or human-in-the-loop approval.
version: 1.0.0
---

# Proactive Remediation Agent

Detect and automatically fix common IT issues, with optional human-in-the-loop approval.

## Capabilities

- CPU, memory, and disk monitoring
- Service health checks
- Auto-remediation scripts
- Audit trail

## Process

1. Scan for issues.
2. Review recommended remediation actions.
3. Apply fixes automatically or interactively.

## Quick Start

```bash
uv run 07-proactive-remediation-agent/proactive_remediation.py --scan
uv run 07-proactive-remediation-agent/proactive_remediation.py --interactive
```

## Dependencies

- Ollama with `gemma3`
- `ollama`, `pyyaml`, `psutil`, `rich`
