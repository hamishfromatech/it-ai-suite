# 📋 Compliance Audit Agent

Automated compliance checking and reporting for HIPAA, PCI-DSS, SOC 2, GDPR, and more. Perfect for MSPs managing compliance for multiple clients.

## Features

- 📜 **Multiple Frameworks** - HIPAA, PCI-DSS, SOC 2, GDPR, ISO 27001
- 🔍 **Automated Checks** - Systematic control verification
- 📊 **Scoring** - Quantified compliance scores
- 🤖 **AI Analysis** - Local LLM-powered insights
- 📝 **Reports** - Markdown, JSON, HTML formats
- 🎯 **Remediation Plans** - Prioritized action items
- 📈 **Trend Tracking** - Track compliance over time

## Quick Start with UV

```bash
# Navigate to the agent
cd 10-compliance-audit-agent

# Run HIPAA audit
uv run compliance_audit.py --framework hipaa --client "Acme Hospital"

# Run PCI-DSS audit
uv run compliance_audit.py --framework pci_dss --client "Retail Corp"

# Run SOC 2 audit
uv run compliance_audit.py --framework soc2 --client "SaaS Company"

# Run GDPR audit
uv run compliance_audit.py --framework gdpr --client "EU Client"

# Specify output format
uv run compliance_audit.py --framework hipaa --client "Acme" --output json
```

## Prerequisites

1. Install Ollama: https://ollama.com
2. Pull a model: `ollama pull gemma3`

## Supported Frameworks

| Framework | Description | Controls |
|-----------|-------------|----------|
| HIPAA | Health Insurance Portability and Accountability Act | Access Control, Encryption, Logging, Data Protection |
| PCI-DSS | Payment Card Industry Data Security Standard | Firewall, Passwords, Card Data, Encryption |
| SOC 2 | Service Organization Control 2 | Access, Network, Encryption, Monitoring, Change Management |
| GDPR | General Data Protection Regulation | Data Processing, Erasure, Privacy by Design, Security, Breach Notification |

## Configuration

Edit `config.yaml` to customize:

```yaml
# Framework settings
frameworks:
  hipaa:
    enabled: true
    version: "2013"
  pci_dss:
    enabled: true
    version: "4.0"

# Scoring thresholds
scoring:
  pass_threshold: 80
  warning_threshold: 60

# Severity weights
severity_weights:
  critical: 10
  high: 7
  medium: 4
  low: 1
```

## Control Categories

| Category | Description | Weight |
|----------|-------------|--------|
| Access Control | Authentication, Authorization, MFA | 1.0 |
| Encryption | Data at Rest, Data in Transit, Key Management | 1.0 |
| Logging & Monitoring | Audit Logs, Retention, Alerting | 0.9 |
| Network Security | Firewall, IDS, Segmentation, VPN | 1.0 |
| Data Protection | Backup, Classification, Retention, Disposal | 1.0 |
| Incident Response | Plan, Team, Communication, Review | 0.8 |

## Example Output

```
╭─────────────────────────────────────────────────────────────────╮
│  📋 Compliance Audit Report                                     │
│  HIPAA Compliance Audit                                         │
│  Client: Acme Hospital                                          │
│  Date: 2024-01-15                                               │
│  Score: 78.5%                                                   │
│  Status: WARNING                                                │
╰─────────────────────────────────────────────────────────────────╯

Compliance by Category
┌────────────────────┬──────────┬───────────┬───────────────┬───────┐
│ Category           │ Controls │ Compliant │ Non-Compliant │ Score │
├────────────────────┼──────────┼───────────┼───────────────┼───────┤
│ Access Control     │ 5        │ 4         │ 1             │ 80.0% │
│ Encryption         │ 1        │ 0         │ 1             │ 0.0%  │
│ Logging            │ 1        │ 1         │ 0             │ 100.0%│
│ Data Protection    │ 1        │ 1         │ 0             │ 100.0%│
└────────────────────┴──────────┴───────────┴───────────────┴───────┘

Non-Compliant Controls: 2
  [CRITICAL] HIPAA-164.312.a.2.iv: Encryption and Decryption
  [HIGH] HIPAA-164.312.a.2.i: Unique User Identification

Summary:
  The organization shows moderate compliance with HIPAA requirements...

Recommendations:
  1. Address 1 critical compliance gap immediately
  2. Remediate 1 high-priority control failure within 30 days
  3. Implement continuous compliance monitoring
```

## Scoring

| Score | Status | Action |
|-------|--------|--------|
| 80-100% | PASS | Continue monitoring |
| 60-79% | WARNING | Remediation required |
| 0-59% | FAIL | Immediate action required |

## Generated Reports

### Markdown Report
- Executive summary
- Compliance scores by category
- Detailed findings
- Recommendations
- Remediation plan

### JSON Report
- Machine-readable format
- Full control details
- All findings and evidence
- Suitable for integration

### HTML Report
- Web-viewable format
- Color-coded severity
- Printable layout
- Shareable with stakeholders

## Remediation Plan

The agent generates a prioritized remediation plan:

| Priority | Due Date | Example |
|----------|----------|---------|
| Critical | 7 days | Implement encryption for ePHI |
| High | 30 days | Configure audit logging |
| Medium | 60 days | Update access control policy |
| Low | 90 days | Document procedures |

## MSP Use Cases

- **Client Onboarding** - Initial compliance assessment
- **Regular Audits** - Quarterly or annual compliance checks
- **Gap Analysis** - Identify compliance gaps
- **Remediation Tracking** - Track progress on fixes
- **Client Reporting** - Professional reports for clients
- **Preparation** - Prepare for formal audits

## Integration

Use as a Python module:

```python
from compliance_audit import ComplianceAuditAgent

agent = ComplianceAuditAgent()

# Run audit
report = agent.run_audit("hipaa", "Acme Hospital")

# Get results
print(f"Score: {report.overall_score}")
print(f"Status: {report.status}")

# Get non-compliant controls
for category in report.categories:
    for control in category.controls:
        if control.status != ComplianceStatus.COMPLIANT:
            print(f"Fix: {control.control_name}")

# Save reports
agent.save_report(report, formats=["markdown", "json"])
```

## Extending Controls

Add custom controls in `config.yaml`:

```yaml
frameworks:
  hipaa:
    controls:
      - id: "CUSTOM-001"
        name: "Custom Security Control"
        description: "Additional security requirement"
        category: "access_control"
        severity: "high"
        requirements:
          - "Requirement 1"
          - "Requirement 2"
        evidence_required:
          - "Policy document"
          - "Configuration screenshot"
        remediation: "Implement the control"
```

## Troubleshooting

**Issue**: "Ollama not available"
- Run: `ollama serve`
- Pull model: `ollama pull gemma3`

**Issue**: Low compliance score
- Review non-compliant controls
- Follow remediation plan
- Re-run audit after fixes

**Issue**: Missing controls
- Check framework is enabled in config
- Verify controls file exists
- Add custom controls if needed

## Best Practices

1. **Run audits regularly** - At least quarterly
2. **Track trends** - Compare scores over time
3. **Prioritize critical** - Address critical findings first
4. **Document evidence** - Keep audit trails
5. **Involve stakeholders** - Share reports with leadership