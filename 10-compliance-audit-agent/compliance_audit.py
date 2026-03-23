#!/usr/bin/env python3
"""
Compliance Audit Agent - Automated compliance checking and reporting.

Supports HIPAA, PCI-DSS, SOC 2, GDPR, and other frameworks.
"""

import argparse
import json
import os
import re
import sys
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Any
import yaml

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False


class ComplianceStatus(Enum):
    COMPLIANT = "compliant"
    NON_COMPLIANT = "non_compliant"
    PARTIAL = "partial"
    NOT_APPLICABLE = "not_applicable"
    NOT_TESTED = "not_tested"


class Severity(Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


@dataclass
class Control:
    """A compliance control/check."""
    id: str
    name: str
    description: str
    category: str
    severity: Severity
    framework: str
    requirements: List[str] = field(default_factory=list)
    evidence_required: List[str] = field(default_factory=list)
    remediation: str = ""


@dataclass
class ControlResult:
    """Result of a control check."""
    control_id: str
    control_name: str
    status: ComplianceStatus
    severity: Severity
    score: float
    evidence: List[str] = field(default_factory=list)
    findings: List[str] = field(default_factory=list)
    remediation: str = ""
    tested_at: str = ""


@dataclass
class CategoryResult:
    """Results for a category of controls."""
    name: str
    total_controls: int
    compliant: int
    non_compliant: int
    partial: int
    not_applicable: int
    score: float
    controls: List[ControlResult] = field(default_factory=list)


@dataclass
class AuditReport:
    """Complete audit report."""
    framework: str
    framework_version: str
    client: str
    audit_date: str
    overall_score: float
    status: str
    categories: List[CategoryResult]
    summary: str
    recommendations: List[str]
    remediation_plan: List[Dict[str, Any]]


class ControlRegistry:
    """Registry of compliance controls."""
    
    def __init__(self):
        self.controls: Dict[str, List[Control]] = {}
        self._load_default_controls()
    
    def _load_default_controls(self):
        """Load default control sets."""
        # HIPAA Controls
        self.controls["hipaa"] = [
            Control(
                id="HIPAA-164.312.a.2.i",
                name="Unique User Identification",
                description="Assign a unique name and/or number for identifying and tracking user identity",
                category="access_control",
                severity=Severity.HIGH,
                framework="hipaa",
                requirements=[
                    "Each user must have a unique identifier",
                    "User IDs must not be shared",
                    "System must track user activities by ID"
                ],
                evidence_required=[
                    "User account policy",
                    "Sample user list",
                    "Audit log samples"
                ],
                remediation="Implement unique user identification policy and technical controls"
            ),
            Control(
                id="HIPAA-164.312.a.2.ii",
                name="Emergency Access Procedure",
                description="Establish procedures for obtaining necessary information during emergencies",
                category="access_control",
                severity=Severity.HIGH,
                framework="hipaa",
                requirements=[
                    "Documented emergency access procedures",
                    "Break-glass mechanism for emergencies",
                    "Audit trail for emergency access"
                ],
                evidence_required=[
                    "Emergency access policy",
                    "Break-glass procedure documentation",
                    "Emergency access logs"
                ],
                remediation="Document and implement emergency access procedures"
            ),
            Control(
                id="HIPAA-164.312.a.2.iv",
                name="Encryption and Decryption",
                description="Implement a mechanism to encrypt and decrypt ePHI",
                category="encryption",
                severity=Severity.CRITICAL,
                framework="hipaa",
                requirements=[
                    "Encryption for data at rest",
                    "Encryption for data in transit",
                    "Key management procedures"
                ],
                evidence_required=[
                    "Encryption policy",
                    "Encryption technology documentation",
                    "Key management procedures"
                ],
                remediation="Implement encryption for all ePHI at rest and in transit"
            ),
            Control(
                id="HIPAA-164.312.b",
                name="Audit Controls",
                description="Implement hardware, software, and/or procedural mechanisms to record and examine activity",
                category="logging",
                severity=Severity.HIGH,
                framework="hipaa",
                requirements=[
                    "Audit logging enabled",
                    "Log retention policy",
                    "Regular log review process"
                ],
                evidence_required=[
                    "Audit log configuration",
                    "Log retention policy",
                    "Log review procedures"
                ],
                remediation="Implement comprehensive audit logging"
            ),
            Control(
                id="HIPAA-164.312.c.1",
                name="Integrity Controls",
                description="Implement policies and procedures to protect ePHI from improper alteration or destruction",
                category="data_protection",
                severity=Severity.HIGH,
                framework="hipaa",
                requirements=[
                    "Data integrity controls",
                    "Change management process",
                    "Backup verification"
                ],
                evidence_required=[
                    "Integrity control documentation",
                    "Change management policy",
                    "Backup verification records"
                ],
                remediation="Implement integrity controls and change management"
            ),
        ]
        
        # PCI-DSS Controls
        self.controls["pci_dss"] = [
            Control(
                id="PCI-1.1",
                name="Firewall Configuration",
                description="Establish and implement firewall and router configuration standards",
                category="network_security",
                severity=Severity.CRITICAL,
                framework="pci_dss",
                requirements=[
                    "Formal firewall configuration standards",
                    "Review of firewall rules at least every 6 months",
                    "Documented approval process for changes"
                ],
                evidence_required=[
                    "Firewall configuration standards",
                    "Rule review documentation",
                    "Change approval records"
                ],
                remediation="Document and implement firewall configuration standards"
            ),
            Control(
                id="PCI-2.1",
                name="Default Passwords",
                description="Always change vendor-supplied defaults before installing a system",
                category="access_control",
                severity=Severity.CRITICAL,
                framework="pci_dss",
                requirements=[
                    "No default passwords in use",
                    "Documented password change procedures",
                    "Inventory of all default settings changed"
                ],
                evidence_required=[
                    "Password policy",
                    "System inventory",
                    "Evidence of default changes"
                ],
                remediation="Change all default passwords and document the process"
            ),
            Control(
                id="PCI-3.1",
                name="Cardholder Data Retention",
                description="Keep cardholder data storage to a minimum",
                category="data_protection",
                severity=Severity.HIGH,
                framework="pci_dss",
                requirements=[
                    "Data retention policy",
                    "Quarterly data disposal",
                    "No unnecessary cardholder data storage"
                ],
                evidence_required=[
                    "Retention policy",
                    "Disposal records",
                    "Data inventory"
                ],
                remediation="Implement and document data retention policy"
            ),
            Control(
                id="PCI-3.4",
                name="Render PAN Unreadable",
                description="Render PAN unreadable anywhere it is stored",
                category="encryption",
                severity=Severity.CRITICAL,
                framework="pci_dss",
                requirements=[
                    "One-way hash with salt",
                    "Truncation",
                    "Index tokens and pads",
                    "Strong cryptography with key management"
                ],
                evidence_required=[
                    "PAN protection method documentation",
                    "Key management procedures",
                    "Cryptography standards"
                ],
                remediation="Implement PAN protection using approved methods"
            ),
            Control(
                id="PCI-4.1",
                name="Encrypt Transmission",
                description="Encrypt transmission of cardholder data across open, public networks",
                category="encryption",
                severity=Severity.CRITICAL,
                framework="pci_dss",
                requirements=[
                    "TLS 1.2 or higher",
                    "Secure protocols only",
                    "Certificate management"
                ],
                evidence_required=[
                    "TLS configuration",
                    "Certificate inventory",
                    "Protocol documentation"
                ],
                remediation="Implement TLS 1.2+ for all cardholder data transmission"
            ),
        ]
        
        # SOC 2 Controls
        self.controls["soc2"] = [
            Control(
                id="SOC2-CC6.1",
                name="Logical Access",
                description="Logical access to software and data is restricted to authorized users",
                category="access_control",
                severity=Severity.HIGH,
                framework="soc2",
                requirements=[
                    "Role-based access control",
                    "Access approval process",
                    "Regular access reviews"
                ],
                evidence_required=[
                    "Access control policy",
                    "Access review records",
                    "Role definitions"
                ],
                remediation="Implement role-based access control and regular reviews"
            ),
            Control(
                id="SOC2-CC6.6",
                name="Boundary Protection",
                description="Security measures to protect boundaries between systems",
                category="network_security",
                severity=Severity.HIGH,
                framework="soc2",
                requirements=[
                    "Firewall implementation",
                    "Network segmentation",
                    "DMZ configuration"
                ],
                evidence_required=[
                    "Network diagram",
                    "Firewall rules",
                    "Segmentation documentation"
                ],
                remediation="Implement network boundary protection"
            ),
            Control(
                id="SOC2-CC6.7",
                name="Data Transmission Security",
                description="Security of data during transmission",
                category="encryption",
                severity=Severity.HIGH,
                framework="soc2",
                requirements=[
                    "Encryption in transit",
                    "Certificate management",
                    "Secure protocols"
                ],
                evidence_required=[
                    "TLS configuration",
                    "Certificate inventory",
                    "Protocol documentation"
                ],
                remediation="Implement encryption for all data transmission"
            ),
            Control(
                id="SOC2-CC7.2",
                name="System Monitoring",
                description="Monitor system components for anomalies",
                category="logging",
                severity=Severity.MEDIUM,
                framework="soc2",
                requirements=[
                    "Log collection",
                    "Anomaly detection",
                    "Alerting mechanisms"
                ],
                evidence_required=[
                    "Monitoring configuration",
                    "Alert rules",
                    "Sample alerts"
                ],
                remediation="Implement comprehensive system monitoring"
            ),
            Control(
                id="SOC2-CC8.1",
                name="Change Management",
                description="Manage changes to technology systems",
                category="data_protection",
                severity=Severity.MEDIUM,
                framework="soc2",
                requirements=[
                    "Change approval process",
                    "Testing requirements",
                    "Rollback procedures"
                ],
                evidence_required=[
                    "Change management policy",
                    "Change records",
                    "Testing documentation"
                ],
                remediation="Implement formal change management process"
            ),
        ]
        
        # GDPR Controls
        self.controls["gdpr"] = [
            Control(
                id="GDPR-Art.5",
                name="Data Processing Principles",
                description="Personal data shall be processed lawfully, fairly and transparently",
                category="data_protection",
                severity=Severity.HIGH,
                framework="gdpr",
                requirements=[
                    "Lawful basis for processing",
                    "Data minimization",
                    "Purpose limitation",
                    "Storage limitation"
                ],
                evidence_required=[
                    "Processing register",
                    "Privacy notices",
                    "Retention schedules"
                ],
                remediation="Document and implement data processing principles"
            ),
            Control(
                id="GDPR-Art.17",
                name="Right to Erasure",
                description="Data subjects have the right to erasure of personal data",
                category="data_protection",
                severity=Severity.HIGH,
                framework="gdpr",
                requirements=[
                    "Erasure request process",
                    "Verification procedures",
                    "Third-party notification"
                ],
                evidence_required=[
                    "Erasure request procedure",
                    "Request handling records",
                    "Third-party agreements"
                ],
                remediation="Implement right to erasure procedures"
            ),
            Control(
                id="GDPR-Art.25",
                name="Privacy by Design",
                description="Implement appropriate technical and organizational measures",
                category="data_protection",
                severity=Severity.HIGH,
                framework="gdpr",
                requirements=[
                    "Privacy impact assessments",
                    "Data protection by default",
                    "Technical safeguards"
                ],
                evidence_required=[
                    "DPIA records",
                    "Privacy design documentation",
                    "Technical controls"
                ],
                remediation="Implement privacy by design principles"
            ),
            Control(
                id="GDPR-Art.32",
                name="Security of Processing",
                description="Implement appropriate security measures",
                category="encryption",
                severity=Severity.CRITICAL,
                framework="gdpr",
                requirements=[
                    "Encryption",
                    "Confidentiality",
                    "Integrity",
                    "Availability"
                ],
                evidence_required=[
                    "Security policy",
                    "Encryption documentation",
                    "Access controls"
                ],
                remediation="Implement comprehensive security measures"
            ),
            Control(
                id="GDPR-Art.33",
                name="Breach Notification",
                description="Notify supervisory authority within 72 hours of breach",
                category="incident_response",
                severity=Severity.CRITICAL,
                framework="gdpr",
                requirements=[
                    "Breach detection",
                    "Notification procedures",
                    "Documentation"
                ],
                evidence_required=[
                    "Breach response plan",
                    "Contact information",
                    "Notification templates"
                ],
                remediation="Implement breach notification procedures"
            ),
        ]
    
    def get_controls(self, framework: str) -> List[Control]:
        """Get all controls for a framework."""
        return self.controls.get(framework.lower().replace("-", "_"), [])


class ComplianceChecker:
    """Performs compliance checks."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.registry = ControlRegistry()
        self.scoring = config.get("scoring", {})
    
    def check_control(self, control: Control) -> ControlResult:
        """Check a single control."""
        # In a real implementation, this would perform actual checks
        # For now, we simulate based on control requirements
        
        # Simulate check results
        # In production, this would:
        # 1. Query actual systems
        # 2. Review configurations
        # 3. Examine logs
        # 4. Interview personnel
        
        # For demo, we'll use a weighted random approach
        import random
        
        # Higher severity controls are more likely to have issues
        severity_weights = {
            Severity.CRITICAL: 0.3,  # 30% chance of non-compliance
            Severity.HIGH: 0.2,
            Severity.MEDIUM: 0.1,
            Severity.LOW: 0.05,
            Severity.INFO: 0.02
        }
        
        non_compliance_chance = severity_weights.get(control.severity, 0.1)
        
        if random.random() < non_compliance_chance:
            status = ComplianceStatus.NON_COMPLIANT
            score = 0.0
        elif random.random() < 0.1:  # 10% chance of partial
            status = ComplianceStatus.PARTIAL
            score = 50.0
        else:
            status = ComplianceStatus.COMPLIANT
            score = 100.0
        
        # Generate findings
        findings = []
        if status == ComplianceStatus.NON_COMPLIANT:
            findings = [f"Requirement not met: {req}" for req in control.requirements[:2]]
        elif status == ComplianceStatus.PARTIAL:
            findings = [f"Partially implemented: {control.requirements[0]}"]
        
        return ControlResult(
            control_id=control.id,
            control_name=control.name,
            status=status,
            severity=control.severity,
            score=score,
            evidence=control.evidence_required if status == ComplianceStatus.COMPLIANT else [],
            findings=findings,
            remediation=control.remediation if status != ComplianceStatus.COMPLIANT else "",
            tested_at=datetime.now().isoformat()
        )
    
    def check_framework(self, framework: str) -> List[CategoryResult]:
        """Check all controls for a framework."""
        controls = self.registry.get_controls(framework)
        
        # Group by category
        categories: Dict[str, List[Control]] = {}
        for control in controls:
            if control.category not in categories:
                categories[control.category] = []
            categories[control.category].append(control)
        
        # Check each category
        results = []
        for category_name, category_controls in categories.items():
            control_results = []
            
            for control in category_controls:
                result = self.check_control(control)
                control_results.append(result)
            
            # Calculate category stats
            compliant = sum(1 for r in control_results if r.status == ComplianceStatus.COMPLIANT)
            non_compliant = sum(1 for r in control_results if r.status == ComplianceStatus.NON_COMPLIANT)
            partial = sum(1 for r in control_results if r.status == ComplianceStatus.PARTIAL)
            not_applicable = sum(1 for r in control_results if r.status == ComplianceStatus.NOT_APPLICABLE)
            
            # Calculate score
            total = len(control_results)
            score = (compliant * 100 + partial * 50) / total if total > 0 else 0
            
            # Get category display name
            category_config = self.config.get("categories", {}).get(category_name, {})
            display_name = category_config.get("name", category_name.replace("_", " ").title())
            
            results.append(CategoryResult(
                name=display_name,
                total_controls=total,
                compliant=compliant,
                non_compliant=non_compliant,
                partial=partial,
                not_applicable=not_applicable,
                score=score,
                controls=control_results
            ))
        
        return results


class ReportGenerator:
    """Generates compliance reports."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.output_dir = Path(config.get("audit", {}).get("output_dir", "./audit_reports"))
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate(self, report: AuditReport, formats: List[str] = None) -> Dict[str, Path]:
        """Generate reports in specified formats."""
        if formats is None:
            formats = ["markdown", "json"]
        
        outputs = {}
        
        if "markdown" in formats:
            outputs["markdown"] = self._generate_markdown(report)
        
        if "json" in formats:
            outputs["json"] = self._generate_json(report)
        
        if "html" in formats:
            outputs["html"] = self._generate_html(report)
        
        return outputs
    
    def _generate_markdown(self, report: AuditReport) -> Path:
        """Generate Markdown report."""
        filepath = self.output_dir / f"{report.framework}_{report.client}_{datetime.now().strftime('%Y%m%d')}.md"
        
        content = f"""# {report.framework} Compliance Audit Report

**Client:** {report.client}  
**Framework:** {report.framework} ({report.framework_version})  
**Audit Date:** {report.audit_date}  
**Overall Score:** {report.overall_score:.1f}%  
**Status:** {report.status}

## Executive Summary

{report.summary}

## Compliance Score

| Category | Controls | Compliant | Non-Compliant | Partial | Score |
|----------|----------|-----------|---------------|----------|-------|
"""
        
        for category in report.categories:
            content += f"| {category.name} | {category.total_controls} | {category.compliant} | {category.non_compliant} | {category.partial} | {category.score:.1f}% |\n"
        
        content += f"\n## Detailed Findings\n\n"
        
        for category in report.categories:
            if category.non_compliant > 0 or category.partial > 0:
                content += f"### {category.name}\n\n"
                
                for control in category.controls:
                    if control.status != ComplianceStatus.COMPLIANT:
                        content += f"#### {control.control_id}: {control.control_name}\n\n"
                        content += f"**Status:** {control.status.value.replace('_', ' ').title()}\n\n"
                        content += f"**Severity:** {control.severity.value.title()}\n\n"
                        
                        if control.findings:
                            content += "**Findings:**\n"
                            for finding in control.findings:
                                content += f"- {finding}\n"
                            content += "\n"
                        
                        if control.remediation:
                            content += f"**Remediation:** {control.remediation}\n\n"
        
        if report.recommendations:
            content += "## Recommendations\n\n"
            for i, rec in enumerate(report.recommendations, 1):
                content += f"{i}. {rec}\n"
        
        if report.remediation_plan:
            content += "\n## Remediation Plan\n\n"
            for item in report.remediation_plan:
                content += f"- [{item['priority']}] {item['action']} (Due: {item['due']})\n"
        
        content += "\n---\n"
        content += f"*Generated by Compliance Audit Agent*\n"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath
    
    def _generate_json(self, report: AuditReport) -> Path:
        """Generate JSON report."""
        filepath = self.output_dir / f"{report.framework}_{report.client}_{datetime.now().strftime('%Y%m%d')}.json"
        
        data = {
            "framework": report.framework,
            "framework_version": report.framework_version,
            "client": report.client,
            "audit_date": report.audit_date,
            "overall_score": report.overall_score,
            "status": report.status,
            "summary": report.summary,
            "recommendations": report.recommendations,
            "remediation_plan": report.remediation_plan,
            "categories": [
                {
                    "name": cat.name,
                    "total_controls": cat.total_controls,
                    "compliant": cat.compliant,
                    "non_compliant": cat.non_compliant,
                    "partial": cat.partial,
                    "score": cat.score,
                    "controls": [
                        {
                            "id": ctrl.control_id,
                            "name": ctrl.control_name,
                            "status": ctrl.status.value,
                            "severity": ctrl.severity.value,
                            "score": ctrl.score,
                            "findings": ctrl.findings,
                            "remediation": ctrl.remediation
                        } for ctrl in cat.controls
                    ]
                } for cat in report.categories
            ]
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
        
        return filepath
    
    def _generate_html(self, report: AuditReport) -> Path:
        """Generate HTML report."""
        filepath = self.output_dir / f"{report.framework}_{report.client}_{datetime.now().strftime('%Y%m%d')}.html"
        
        # Score color
        if report.overall_score >= 80:
            score_color = "#28a745"
        elif report.overall_score >= 60:
            score_color = "#ffc107"
        else:
            score_color = "#dc3545"
        
        content = f"""<!DOCTYPE html>
<html>
<head>
    <title>{report.framework} Compliance Audit Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1, h2, h3 {{ color: #333; }}
        .score {{ font-size: 48px; font-weight: bold; color: {score_color}; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #4CAF50; color: white; }}
        .compliant {{ background-color: #d4edda; }}
        .non-compliant {{ background-color: #f8d7da; }}
        .partial {{ background-color: #fff3cd; }}
        .critical {{ color: #dc3545; font-weight: bold; }}
        .high {{ color: #fd7e14; font-weight: bold; }}
        .medium {{ color: #ffc107; }}
        .low {{ color: #28a745; }}
    </style>
</head>
<body>
    <h1>{report.framework} Compliance Audit Report</h1>
    <p><strong>Client:</strong> {report.client}</p>
    <p><strong>Framework:</strong> {report.framework} ({report.framework_version})</p>
    <p><strong>Audit Date:</strong> {report.audit_date}</p>
    <p><strong>Overall Score:</strong> <span class="score">{report.overall_score:.1f}%</span></p>
    <p><strong>Status:</strong> {report.status}</p>
    
    <h2>Executive Summary</h2>
    <p>{report.summary}</p>
    
    <h2>Compliance by Category</h2>
    <table>
        <tr>
            <th>Category</th>
            <th>Controls</th>
            <th>Compliant</th>
            <th>Non-Compliant</th>
            <th>Partial</th>
            <th>Score</th>
        </tr>
"""
        
        for cat in report.categories:
            row_class = "compliant" if cat.score >= 80 else "partial" if cat.score >= 60 else "non-compliant"
            content += f"        <tr class=\"{row_class}\">\n"
            content += f"            <td>{cat.name}</td>\n"
            content += f"            <td>{cat.total_controls}</td>\n"
            content += f"            <td>{cat.compliant}</td>\n"
            content += f"            <td>{cat.non_compliant}</td>\n"
            content += f"            <td>{cat.partial}</td>\n"
            content += f"            <td>{cat.score:.1f}%</td>\n"
            content += f"        </tr>\n"
        
        content += """    </table>
    
    <h2>Findings</h2>
"""
        
        for cat in report.categories:
            if cat.non_compliant > 0 or cat.partial > 0:
                content += f"    <h3>{cat.name}</h3>\n"
                content += "    <table>\n"
                content += "        <tr><th>Control</th><th>Status</th><th>Severity</th><th>Findings</th></tr>\n"
                
                for ctrl in cat.controls:
                    if ctrl.status != ComplianceStatus.COMPLIANT:
                        content += f"        <tr>\n"
                        content += f"            <td>{ctrl.control_id}<br><small>{ctrl.control_name}</small></td>\n"
                        content += f"            <td class=\"{ctrl.status.value}\">{ctrl.status.value.replace('_', ' ').title()}</td>\n"
                        content += f"            <td class=\"{ctrl.severity.value}\">{ctrl.severity.value.title()}</td>\n"
                        content += f"            <td>{'<br>'.join(ctrl.findings)}</td>\n"
                        content += f"        </tr>\n"
                
                content += "    </table>\n"
        
        if report.recommendations:
            content += "    <h2>Recommendations</h2>\n    <ol>\n"
            for rec in report.recommendations:
                content += f"        <li>{rec}</li>\n"
            content += "    </ol>\n"
        
        content += """
</body>
</html>"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath


class AIAnalyzer:
    """AI-powered analysis for compliance."""
    
    def __init__(self, model: str = "gemma3", temperature: float = 0.2):
        self.model = model
        self.temperature = temperature
        self._available = self._check_ollama()
    
    def _check_ollama(self) -> bool:
        """Check if Ollama is available."""
        if not OLLAMA_AVAILABLE:
            return False
        try:
            ollama.list()
            return True
        except:
            return False
    
    def generate_summary(self, report: AuditReport) -> str:
        """Generate executive summary."""
        if not self._available:
            return self._stub_summary(report)
        
        prompt = f"""Generate an executive summary for this compliance audit report.

Framework: {report.framework}
Overall Score: {report.overall_score:.1f}%
Status: {report.status}

Category Scores:
{json.dumps([{'category': c.name, 'score': c.score, 'non_compliant': c.non_compliant} for c in report.categories], indent=2)}

Provide a 2-3 paragraph summary for executive leadership.
Focus on overall compliance posture, key risks, and recommended actions."""

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are a compliance auditor writing executive summaries.'},
                    {'role': 'user', 'content': prompt}
                ],
                options={'temperature': self.temperature}
            )
            return response['message']['content']
        except:
            return self._stub_summary(report)
    
    def generate_recommendations(self, report: AuditReport) -> List[str]:
        """Generate prioritized recommendations."""
        if not self._available:
            return self._stub_recommendations(report)
        
        # Collect non-compliant controls
        issues = []
        for cat in report.categories:
            for ctrl in cat.controls:
                if ctrl.status != ComplianceStatus.COMPLIANT:
                    issues.append({
                        "id": ctrl.control_id,
                        "name": ctrl.control_name,
                        "severity": ctrl.severity.value,
                        "category": cat.name
                    })
        
        prompt = f"""Based on this compliance audit, provide 5 prioritized recommendations.

Framework: {report.framework}
Overall Score: {report.overall_score:.1f}%

Non-Compliant Controls:
{json.dumps(issues[:10], indent=2)}

Provide actionable recommendations in order of priority."""

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are a compliance consultant providing recommendations.'},
                    {'role': 'user', 'content': prompt}
                ],
                options={'temperature': self.temperature}
            )
            
            content = response['message']['content']
            recommendations = []
            for line in content.split('\n'):
                line = line.strip()
                if line and (line[0].isdigit() or line.startswith('-')):
                    rec = line.lstrip('0123456789.-) ').strip()
                    if rec:
                        recommendations.append(rec)
            
            return recommendations[:5]
        except:
            return self._stub_recommendations(report)
    
    def _stub_summary(self, report: AuditReport) -> str:
        """Generate stub summary."""
        if report.overall_score >= 80:
            return f"The organization demonstrates strong compliance with {report.framework} requirements, achieving an overall score of {report.overall_score:.1f}%. Key controls are properly implemented and maintained. Minor improvements in non-compliant areas will further strengthen the security posture."
        elif report.overall_score >= 60:
            return f"The organization shows moderate compliance with {report.framework} requirements, with an overall score of {report.overall_score:.1f}%. While many controls are properly implemented, several areas require attention to achieve full compliance. A focused remediation effort is recommended."
        else:
            return f"The organization has significant compliance gaps with {report.framework} requirements, achieving only {report.overall_score:.1f}%. Immediate action is required to address critical control failures. A comprehensive remediation plan should be developed and executed."
    
    def _stub_recommendations(self, report: AuditReport) -> List[str]:
        """Generate stub recommendations."""
        recommendations = []
        
        # Based on non-compliant controls
        critical_issues = []
        high_issues = []
        
        for cat in report.categories:
            for ctrl in cat.controls:
                if ctrl.status == ComplianceStatus.NON_COMPLIANT:
                    if ctrl.severity == Severity.CRITICAL:
                        critical_issues.append(ctrl)
                    elif ctrl.severity == Severity.HIGH:
                        high_issues.append(ctrl)
        
        if critical_issues:
            recommendations.append(f"Address {len(critical_issues)} critical compliance gaps immediately")
        if high_issues:
            recommendations.append(f"Remediate {len(high_issues)} high-priority control failures within 30 days")
        
        recommendations.append("Implement continuous compliance monitoring")
        recommendations.append("Conduct regular security awareness training")
        recommendations.append("Establish a formal remediation tracking process")
        
        return recommendations[:5]


class ComplianceAuditAgent:
    """Main orchestrator for compliance audits."""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
        
        self.checker = ComplianceChecker(self.config)
        self.report_generator = ReportGenerator(self.config)
        self.ai_analyzer = AIAnalyzer(
            model=self.config.get("ai", {}).get("model", "gemma3"),
            temperature=self.config.get("ai", {}).get("temperature", 0.2)
        )
        
        self.console = Console() if RICH_AVAILABLE else None
    
    def _load_config(self) -> Dict:
        """Load configuration."""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        return {"frameworks": {}, "audit": {}, "scoring": {}}
    
    def run_audit(self, framework: str, client: str) -> AuditReport:
        """Run a compliance audit."""
        # Get framework config
        framework_config = self.config.get("frameworks", {}).get(framework.lower().replace("-", "_"), {})
        framework_name = framework_config.get("name", framework.upper())
        framework_version = framework_config.get("version", "1.0")
        
        if self.console:
            self.console.print(f"\n[bold blue]Running {framework_name} Audit for {client}[/bold blue]\n")
        else:
            print(f"\nRunning {framework_name} Audit for {client}\n")
        
        # Check controls
        if self.console:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                task = progress.add_task("Checking controls...", total=None)
                categories = self.checker.check_framework(framework)
        else:
            print("[INFO] Checking controls...")
            categories = self.checker.check_framework(framework)
        
        # Calculate overall score
        total_controls = sum(c.total_controls for c in categories)
        total_score = sum(c.score * c.total_controls for c in categories)
        overall_score = total_score / total_controls if total_controls > 0 else 0
        
        # Determine status
        pass_threshold = self.config.get("scoring", {}).get("pass_threshold", 80)
        warning_threshold = self.config.get("scoring", {}).get("warning_threshold", 60)
        
        if overall_score >= pass_threshold:
            status = "PASS"
        elif overall_score >= warning_threshold:
            status = "WARNING"
        else:
            status = "FAIL"
        
        # Create report
        report = AuditReport(
            framework=framework_name,
            framework_version=framework_version,
            client=client,
            audit_date=datetime.now().isoformat(),
            overall_score=overall_score,
            status=status,
            categories=categories,
            summary="",
            recommendations=[],
            remediation_plan=[]
        )
        
        # Generate AI analysis
        if self.config.get("ai", {}).get("enabled", True):
            if self.console:
                with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                    task = progress.add_task("Generating AI analysis...", total=None)
                    report.summary = self.ai_analyzer.generate_summary(report)
                    report.recommendations = self.ai_analyzer.generate_recommendations(report)
            else:
                print("[INFO] Generating AI analysis...")
                report.summary = self.ai_analyzer.generate_summary(report)
                report.recommendations = self.ai_analyzer.generate_recommendations(report)
        else:
            report.summary = self.ai_analyzer._stub_summary(report)
            report.recommendations = self.ai_analyzer._stub_recommendations(report)
        
        # Generate remediation plan
        report.remediation_plan = self._generate_remediation_plan(report)
        
        return report
    
    def _generate_remediation_plan(self, report: AuditReport) -> List[Dict[str, Any]]:
        """Generate remediation plan from findings."""
        plan = []
        
        for cat in report.categories:
            for ctrl in cat.controls:
                if ctrl.status == ComplianceStatus.NON_COMPLIANT:
                    priority = "Critical" if ctrl.severity == Severity.CRITICAL else \
                               "High" if ctrl.severity == Severity.HIGH else \
                               "Medium" if ctrl.severity == Severity.MEDIUM else "Low"
                    
                    due_days = 7 if priority == "Critical" else \
                               30 if priority == "High" else \
                               60 if priority == "Medium" else 90
                    
                    plan.append({
                        "control_id": ctrl.control_id,
                        "control_name": ctrl.control_name,
                        "priority": priority,
                        "action": ctrl.remediation or f"Remediate {ctrl.control_name}",
                        "due": (datetime.now() + timedelta(days=due_days)).strftime("%Y-%m-%d")
                    })
        
        # Sort by priority
        priority_order = {"Critical": 0, "High": 1, "Medium": 2, "Low": 3}
        plan.sort(key=lambda x: priority_order.get(x["priority"], 4))
        
        return plan
    
    def display_report(self, report: AuditReport):
        """Display audit report."""
        if self.console:
            self._display_rich_report(report)
        else:
            self._display_plain_report(report)
    
    def _display_rich_report(self, report: AuditReport):
        """Display report with rich formatting."""
        # Score color
        if report.overall_score >= 80:
            score_color = "green"
        elif report.overall_score >= 60:
            score_color = "yellow"
        else:
            score_color = "red"
        
        self.console.print(Panel.fit(
            f"[bold]{report.framework} Compliance Audit[/bold]\n"
            f"Client: {report.client}\n"
            f"Date: {report.audit_date[:10]}\n"
            f"Score: [{score_color}]{report.overall_score:.1f}%[/{score_color}]\n"
            f"Status: {report.status}",
            title="📋 Compliance Audit Report"
        ))
        
        # Categories table
        table = Table(title="Compliance by Category")
        table.add_column("Category", style="cyan")
        table.add_column("Controls", justify="right")
        table.add_column("Compliant", justify="right")
        table.add_column("Non-Compliant", justify="right")
        table.add_column("Score", justify="right")
        
        for cat in report.categories:
            score_color = "green" if cat.score >= 80 else "yellow" if cat.score >= 60 else "red"
            table.add_row(
                cat.name,
                str(cat.total_controls),
                str(cat.compliant),
                str(cat.non_compliant),
                f"[{score_color}]{cat.score:.1f}%[/{score_color}]"
            )
        
        self.console.print(table)
        
        # Findings
        non_compliant_count = sum(c.non_compliant for c in report.categories)
        if non_compliant_count > 0:
            self.console.print(f"\n[bold]Non-Compliant Controls: {non_compliant_count}[/bold]")
            
            for cat in report.categories:
                for ctrl in cat.controls:
                    if ctrl.status == ComplianceStatus.NON_COMPLIANT:
                        severity_color = {"critical": "red", "high": "yellow", "medium": "blue", "low": "green"}.get(ctrl.severity.value, "white")
                        self.console.print(f"  [{severity_color}]{ctrl.severity.value.upper()}[/{severity_color}] {ctrl.control_id}: {ctrl.control_name}")
        
        # Summary
        self.console.print(f"\n[bold]Summary:[/bold]")
        self.console.print(f"  {report.summary[:200]}...")
        
        # Recommendations
        if report.recommendations:
            self.console.print(f"\n[bold]Recommendations:[/bold]")
            for i, rec in enumerate(report.recommendations[:5], 1):
                self.console.print(f"  {i}. {rec}")
    
    def _display_plain_report(self, report: AuditReport):
        """Display report in plain text."""
        print("\n" + "="*60)
        print(f"{report.framework} Compliance Audit Report")
        print("="*60)
        print(f"Client: {report.client}")
        print(f"Date: {report.audit_date[:10]}")
        print(f"Score: {report.overall_score:.1f}%")
        print(f"Status: {report.status}")
        
        print("\nCompliance by Category:")
        print("-"*60)
        for cat in report.categories:
            print(f"  {cat.name}: {cat.score:.1f}% ({cat.compliant}/{cat.total_controls} compliant)")
        
        non_compliant_count = sum(c.non_compliant for c in report.categories)
        if non_compliant_count > 0:
            print(f"\nNon-Compliant Controls: {non_compliant_count}")
            for cat in report.categories:
                for ctrl in cat.controls:
                    if ctrl.status == ComplianceStatus.NON_COMPLIANT:
                        print(f"  [{ctrl.severity.value.upper()}] {ctrl.control_id}: {ctrl.control_name}")
        
        print(f"\nSummary:")
        print(f"  {report.summary[:200]}...")
        
        if report.recommendations:
            print("\nRecommendations:")
            for i, rec in enumerate(report.recommendations[:5], 1):
                print(f"  {i}. {rec}")
    
    def save_report(self, report: AuditReport, formats: List[str] = None) -> Dict[str, Path]:
        """Save report to files."""
        return self.report_generator.generate(report, formats)


def main():
    parser = argparse.ArgumentParser(
        description='Compliance Audit Agent - Automated compliance checking'
    )
    parser.add_argument('--framework', '-f', required=True, 
                       choices=['hipaa', 'pci_dss', 'soc2', 'gdpr'],
                       help='Compliance framework to audit')
    parser.add_argument('--client', '-c', required=True, help='Client name')
    parser.add_argument('--config', default='config.yaml', help='Configuration file')
    parser.add_argument('--output', '-o', choices=['markdown', 'json', 'html', 'all'],
                       default='all', help='Output format')
    
    args = parser.parse_args()
    
    # Initialize agent
    agent = ComplianceAuditAgent(config_path=args.config)
    
    # Run audit
    report = agent.run_audit(args.framework, args.client)
    
    # Display report
    agent.display_report(report)
    
    # Save report
    formats = ["markdown", "json", "html"] if args.output == "all" else [args.output]
    outputs = agent.save_report(report, formats)
    
    if agent.console:
        for fmt, path in outputs.items():
            agent.console.print(f"[green]Report saved: {path}[/green]")
    else:
        for fmt, path in outputs.items():
            print(f"[INFO] Report saved: {path}")


if __name__ == '__main__':
    main()
