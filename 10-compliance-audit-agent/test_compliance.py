#!/usr/bin/env python3
from compliance_audit import ComplianceAuditAgent

agent = ComplianceAuditAgent()
report = agent.run_audit("hipaa", "Test Hospital")
agent.display_report(report)