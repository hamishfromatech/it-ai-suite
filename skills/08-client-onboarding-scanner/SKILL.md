---
name: Client Onboarding Scanner
description: This skill should be used when the user asks to "onboard a new client", "scan client network", "discover client devices", "run onboarding scanner", or mentions new client discovery, security posture assessment, onboarding documentation, or network inventory.
version: 1.0.0
---

# Client Onboarding Scanner

Automated discovery and documentation for new MSP clients.

## Capabilities

- Network device discovery
- Security posture assessment
- Quick wins identification
- Auto-generated documentation (MD, JSON, HTML)

## Process

1. Set the client name and network range.
2. Run the scanner.
3. Review generated documentation and recommendations.

## Quick Start

```bash
uv run 08-client-onboarding-scanner/onboarding_scanner.py --client "Acme Corp" --network 192.168.1.0/24
```

## Dependencies

- `nmap` installed and on PATH
- Ollama with `gemma3`
- `ollama`, `pyyaml`, `jinja2`, `rich`, `python-nmap`
