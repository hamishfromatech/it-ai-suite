---
name: Compliance Audit Agent
description: This skill should be used when the user asks to "run a compliance audit", "check hipaa compliance", "check pci dss", "check soc2", "check gdpr", "run compliance agent", or mentions compliance framework, control verification, remediation plan, or audit scoring.
version: 1.0.0
---

# Compliance Audit Agent

Automated compliance checking for HIPAA, PCI-DSS, SOC 2, and GDPR frameworks.

## Capabilities

- Multi-framework control verification
- Compliance scoring (0-100)
- AI-generated remediation plans
- Multi-format reports (MD, JSON, HTML)

## Process

1. Choose a framework and client.
2. Run the audit.
3. Review the score, findings, and remediation plan.

## Quick Start

```bash
uv run 10-compliance-audit-agent/compliance_audit.py --framework hipaa --client "Test Hospital"
uv run 10-compliance-audit-agent/compliance_audit.py --framework pci_dss --client "Retailer"
uv run 10-compliance-audit-agent/compliance_audit.py --framework soc2 --client "SaaS Company"
uv run 10-compliance-audit-agent/compliance_audit.py --framework gdpr --client "EU Client"
```

## Dependencies

- Ollama with `gemma3`
- `ollama`, `pyyaml`, `jinja2`, `rich`
