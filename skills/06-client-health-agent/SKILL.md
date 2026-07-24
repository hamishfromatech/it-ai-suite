---
name: Client Health Agent
description: This skill should be used when the user asks to "check client health", "run health checks", "generate a health report", "run client health agent", or mentions MSP health checks, client health scores, morning health report, or orchestrated monitoring.
version: 1.0.0
---

# Client Health Agent

Orchestrate all tools and generate consolidated health reports for MSP clients.

## Capabilities

- Run multiple tools automatically
- Calculate weighted health scores (A+ to F)
- Generate AI-powered executive summaries
- Multi-client support

## Process

1. Configure clients in `config.yaml`.
2. Run health checks for one client or all clients.
3. Review the report and action items.

## Quick Start

```bash
uv run 06-client-health-agent/client_health_agent.py --all
uv run 06-client-health-agent/client_health_agent.py --client acme --output json
```

## Dependencies

- Ollama with `gemma3`
- `ollama`, `pyyaml`, `jinja2`, `schedule`, `rich`
