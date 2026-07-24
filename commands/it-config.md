---
description: Inspect or update configuration for an IT Companies AI Suite app
argument-hint: [app-name-or-number]
allowed-tools: Read, Write, Bash(*)
---

# /it-config

Inspect and guide edits for an app's `config.yaml` and validate prerequisites.

## Steps

1. **Map `$1` to the app directory** using the same alias table as `/it-run`.
2. **Read `0N-<app>/config.yaml`** if it exists. Display it in a code block and explain each section.
3. **If the app has no `config.yaml`**, note that and point to the app's README for configuration options.
4. **Validate prerequisites**:
   - Check Ollama status with `ollama list` for apps that use LLMs.
   - Check `nmap` availability for apps 04 and 08.
   - Check `uv` availability.
5. **Offer to update the config** if the user wants to change settings.

## Common config sections

| Section | Purpose |
|---------|---------|
| `ai.model` | Default local LLM (usually `gemma3`) |
| `ai.temperature` | Sampling temperature |
| `thresholds.cpu_critical` | CPU usage alert threshold |
| `thresholds.memory_warning` | Memory usage warning threshold |
| `thresholds.disk_critical` | Disk usage critical threshold |
| `clients` | List of MSP clients (for health/onboarding apps) |

## Example usage

- `/it-config client-health-agent` — show health agent config and Ollama status
- `/it-config 04` — show network monitor config and nmap status
- `/it-config kb-chatbot` — show knowledge base chatbot config

## If the app name is missing or unknown

List the 10 apps and ask the user to specify one.
