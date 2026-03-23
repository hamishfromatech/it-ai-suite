#!/usr/bin/env python3
"""
Client Onboarding Scanner - Automated discovery and documentation for new clients.

Scans networks, inventories assets, assesses security posture, and generates
comprehensive documentation for MSP client onboarding.
"""

import argparse
import json
import os
import platform
import re
import socket
import subprocess
import sys
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
import yaml

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

try:
    import nmap
    NMAP_AVAILABLE = True
except ImportError:
    NMAP_AVAILABLE = False

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False


@dataclass
class NetworkDevice:
    """Discovered network device."""
    ip: str
    hostname: str = ""
    mac: str = ""
    os: str = ""
    ports: List[Dict[str, Any]] = field(default_factory=list)
    services: List[str] = field(default_factory=list)
    device_type: str = "unknown"
    risk_score: int = 0
    notes: str = ""


@dataclass
class SecurityFinding:
    """Security assessment finding."""
    severity: str
    category: str
    title: str
    description: str
    device: str
    recommendation: str
    risk_score: int


@dataclass
class QuickWin:
    """Quick win recommendation."""
    category: str
    priority: int
    title: str
    description: str
    effort: str  # low, medium, high
    impact: str  # low, medium, high
    steps: List[str] = field(default_factory=list)


@dataclass
class ClientProfile:
    """Complete client profile."""
    name: str
    scan_date: str
    network_range: str
    devices: List[NetworkDevice]
    security_findings: List[SecurityFinding]
    quick_wins: List[QuickWin]
    risk_score: int
    summary: str
    recommendations: List[str]


class NetworkScanner:
    """Scans network for devices and services."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.network_config = config.get("scan", {}).get("network", {})
        self.timeout = self.network_config.get("timeout", 300)
        self.ports = self.network_config.get("ports", "22,80,443,3389,5900,5985,8080,8443")
        
        if NMAP_AVAILABLE:
            self.nm = nmap.PortScanner()
        else:
            self.nm = None
    
    def scan_network(self, target: str) -> List[NetworkDevice]:
        """Scan a network range for devices."""
        devices = []
        
        if self.nm:
            devices = self._scan_with_nmap(target)
        else:
            devices = self._scan_with_ping(target)
        
        return devices
    
    def _scan_with_nmap(self, target: str) -> List[NetworkDevice]:
        """Scan using python-nmap."""
        devices = []
        
        try:
            # Host discovery
            self.nm.scan(target, arguments='-sn')
            
            for host in self.nm.all_hosts():
                device = NetworkDevice(
                    ip=host,
                    hostname=self.nm[host].hostname() or "",
                    mac=self._get_mac(host),
                    os=self._detect_os(host)
                )
                devices.append(device)
            
            # Port scan discovered hosts
            for device in devices:
                self._scan_ports(device)
                device.device_type = self._guess_device_type(device)
        
        except Exception as e:
            print(f"[ERROR] Nmap scan failed: {e}")
        
        return devices
    
    def _scan_with_ping(self, target: str) -> List[NetworkDevice]:
        """Fallback scan using ping."""
        devices = []
        
        # Simple ping sweep
        try:
            if platform.system() == 'Windows':
                result = subprocess.run(
                    f'ping -n 1 -w 1000 {target}',
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=60
                )
            else:
                result = subprocess.run(
                    f'ping -c 1 -W 1 {target}',
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=60
                )
            
            # Parse output for responding hosts
            # This is a simplified version
            if 'reply' in result.stdout.lower() or 'bytes from' in result.stdout.lower():
                device = NetworkDevice(ip=target)
                devices.append(device)
        
        except Exception as e:
            print(f"[WARNING] Ping scan failed: {e}")
        
        return devices
    
    def _scan_ports(self, device: NetworkDevice):
        """Scan ports on a device."""
        try:
            self.nm.scan(device.ip, self.ports, arguments='-sV')
            
            if device.ip in self.nm.all_hosts():
                for proto in self.nm[device.ip].all_protocols():
                    ports = self.nm[device.ip][proto].keys()
                    for port in ports:
                        state = self.nm[device.ip][proto][port]['state']
                        service = self.nm[device.ip][proto][port].get('name', 'unknown')
                        version = self.nm[device.ip][proto][port].get('version', '')
                        
                        device.ports.append({
                            "port": port,
                            "protocol": proto,
                            "state": state,
                            "service": service,
                            "version": version
                        })
                        
                        if state == 'open':
                            device.services.append(f"{service}/{port}")
        
        except Exception as e:
            print(f"[WARNING] Port scan failed for {device.ip}: {e}")
    
    def _get_mac(self, host: str) -> str:
        """Get MAC address for a host."""
        try:
            if host in self.nm.all_hosts():
                if 'addresses' in self.nm[host]:
                    return self.nm[host]['addresses'].get('mac', '')
        except:
            pass
        return ""
    
    def _detect_os(self, host: str) -> str:
        """Detect operating system."""
        try:
            if host in self.nm.all_hosts():
                if 'osmatch' in self.nm[host]:
                    os_matches = self.nm[host]['osmatch']
                    if os_matches:
                        return os_matches[0].get('name', 'unknown')
        except:
            pass
        return "unknown"
    
    def _guess_device_type(self, device: NetworkDevice) -> str:
        """Guess device type based on services."""
        services_lower = [s.lower() for s in device.services]
        
        if any('http' in s or 'https' in s for s in services_lower):
            if any('3306' in s or '5432' in s for s in services_lower):
                return "web_server"
            return "web_server"
        
        if 'ssh/22' in services_lower:
            if any('3306' in s or '5432' in s for s in services_lower):
                return "database_server"
            return "linux_server"
        
        if 'ms-wbt-server/3389' in services_lower or 'rdp' in str(services_lower):
            return "windows_server"
        
        if 'vnc' in str(services_lower):
            return "workstation"
        
        if any('printer' in s for s in services_lower):
            return "printer"
        
        if any('router' in s or 'gateway' in s for s in services_lower):
            return "network_device"
        
        return "unknown"


class SecurityAssessor:
    """Assesses security posture of discovered devices."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.security_config = config.get("security", {})
        self.risk_weights = self.security_config.get("risk_weights", {})
    
    def assess_device(self, device: NetworkDevice) -> List[SecurityFinding]:
        """Assess security of a single device."""
        findings = []
        
        # Check open ports
        if self.security_config.get("check_open_ports", True):
            findings.extend(self._check_ports(device))
        
        # Check for default services
        findings.extend(self._check_default_services(device))
        
        # Check for outdated indicators
        if self.security_config.get("check_outdated_software", True):
            findings.extend(self._check_outdated(device))
        
        return findings
    
    def _check_ports(self, device: NetworkDevice) -> List[SecurityFinding]:
        """Check for risky open ports."""
        findings = []
        
        risky_ports = {
            23: ("Telnet", "high", "Use SSH instead"),
            21: ("FTP", "medium", "Use SFTP or SCP"),
            3389: ("RDP", "medium", "Ensure strong authentication"),
            5900: ("VNC", "medium", "Use VPN or SSH tunnel"),
            445: ("SMB", "high", "Restrict to internal network"),
            135: ("RPC", "medium", "Restrict access"),
            139: ("NetBIOS", "medium", "Disable if not needed"),
            5985: ("WinRM", "medium", "Use HTTPS (5986) instead"),
        }
        
        for port_info in device.ports:
            port = port_info.get("port")
            if port in risky_ports and port_info.get("state") == "open":
                service, severity, recommendation = risky_ports[port]
                findings.append(SecurityFinding(
                    severity=severity,
                    category="Open Ports",
                    title=f"Insecure {service} Port Open",
                    description=f"Port {port} ({service}) is open on {device.ip}",
                    device=device.ip,
                    recommendation=recommendation,
                    risk_score=self.risk_weights.get("open_port", 2)
                ))
        
        return findings
    
    def _check_default_services(self, device: NetworkDevice) -> List[SecurityFinding]:
        """Check for default/weak configurations."""
        findings = []
        
        # Check for common default ports that might indicate default configs
        default_indicators = [
            (8080, "HTTP Alt", "May indicate default application server"),
            (8443, "HTTPS Alt", "Check for default certificates"),
            (3306, "MySQL", "Check for default root access"),
            (5432, "PostgreSQL", "Check for default postgres user"),
        ]
        
        for port_info in device.ports:
            port = port_info.get("port")
            if port in [p[0] for p in default_indicators] and port_info.get("state") == "open":
                for p, service, note in default_indicators:
                    if p == port:
                        findings.append(SecurityFinding(
                            severity="low",
                            category="Default Services",
                            title=f"{service} Detected",
                            description=f"{note} on {device.ip}",
                            device=device.ip,
                            recommendation="Verify non-default credentials configured",
                            risk_score=1
                        ))
        
        return findings
    
    def _check_outdated(self, device: NetworkDevice) -> List[SecurityFinding]:
        """Check for outdated software indicators."""
        findings = []
        
        # This would typically check version numbers against CVE databases
        # Simplified version for demonstration
        
        for port_info in device.ports:
            version = port_info.get("version", "")
            if version and self._is_outdated(version):
                findings.append(SecurityFinding(
                    severity="medium",
                    category="Outdated Software",
                    title=f"Outdated {port_info.get('service', 'Service')}",
                    description=f"Version {version} may be outdated on {device.ip}",
                    device=device.ip,
                    recommendation="Update to latest stable version",
                    risk_score=self.risk_weights.get("outdated_os", 5)
                ))
        
        return findings
    
    def _is_outdated(self, version: str) -> bool:
        """Check if version is outdated (simplified)."""
        # This is a placeholder - real implementation would check against CVE DB
        outdated_patterns = [
            r"2\.[0-3]\.",  # Old Apache 2.x
            r"5\.[0-6]\.",  # Old PHP
            r"OpenSSH_6\.",  # Old OpenSSH
        ]
        
        for pattern in outdated_patterns:
            if re.search(pattern, version):
                return True
        return False
    
    def calculate_risk_score(self, findings: List[SecurityFinding]) -> int:
        """Calculate overall risk score."""
        score = 0
        for finding in findings:
            if finding.severity == "critical":
                score += self.risk_weights.get("critical_vulnerability", 10)
            elif finding.severity == "high":
                score += self.risk_weights.get("high_vulnerability", 7)
            elif finding.severity == "medium":
                score += self.risk_weights.get("medium_vulnerability", 4)
            else:
                score += self.risk_weights.get("low_vulnerability", 1)
        
        return min(score, 100)  # Cap at 100


class QuickWinAnalyzer:
    """Identifies quick wins for new clients."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.quick_wins_config = config.get("quick_wins", {}).get("categories", [])
    
    def analyze(self, devices: List[NetworkDevice], findings: List[SecurityFinding]) -> List[QuickWin]:
        """Analyze devices and findings for quick wins."""
        quick_wins = []
        
        # Security quick wins
        quick_wins.extend(self._find_security_quick_wins(findings))
        
        # Performance quick wins
        quick_wins.extend(self._find_performance_quick_wins(devices))
        
        # Backup quick wins
        quick_wins.extend(self._find_backup_quick_wins(devices))
        
        # Sort by priority
        quick_wins.sort(key=lambda x: x.priority)
        
        return quick_wins
    
    def _find_security_quick_wins(self, findings: List[SecurityFinding]) -> List[QuickWin]:
        """Find security-related quick wins."""
        wins = []
        
        # Check for insecure ports
        insecure_ports = [f for f in findings if f.category == "Open Ports"]
        if insecure_ports:
            wins.append(QuickWin(
                category="Security",
                priority=1,
                title="Close Insecure Ports",
                description=f"Found {len(insecure_ports)} insecure open ports across devices",
                effort="low",
                impact="high",
                steps=[
                    "Identify all open ports using scan results",
                    "Disable unnecessary services",
                    "Configure firewall rules to block insecure ports",
                    "Document allowed ports and services"
                ]
            ))
        
        # Check for default credentials
        default_services = [f for f in findings if f.category == "Default Services"]
        if default_services:
            wins.append(QuickWin(
                category="Security",
                priority=1,
                title="Change Default Credentials",
                description=f"Found {len(default_services)} services that may have default configs",
                effort="low",
                impact="high",
                steps=[
                    "Audit all services for default credentials",
                    "Change default passwords immediately",
                    "Implement password policy",
                    "Document all service accounts"
                ]
            ))
        
        return wins
    
    def _find_performance_quick_wins(self, devices: List[NetworkDevice]) -> List[QuickWin]:
        """Find performance-related quick wins."""
        wins = []
        
        # Check for potential performance issues
        # This would typically involve actual metrics collection
        # Simplified version for demonstration
        
        web_servers = [d for d in devices if d.device_type == "web_server"]
        if len(web_servers) > 0:
            wins.append(QuickWin(
                category="Performance",
                priority=2,
                title="Web Server Optimization",
                description=f"Found {len(web_servers)} web servers to optimize",
                effort="medium",
                impact="medium",
                steps=[
                    "Enable compression (gzip/brotli)",
                    "Configure caching headers",
                    "Enable HTTP/2",
                    "Review and optimize SSL/TLS settings"
                ]
            ))
        
        return wins
    
    def _find_backup_quick_wins(self, devices: List[NetworkDevice]) -> List[QuickWin]:
        """Find backup-related quick wins."""
        wins = []
        
        # Check for database servers
        db_servers = [d for d in devices if "database" in d.device_type]
        if db_servers:
            wins.append(QuickWin(
                category="Backup",
                priority=3,
                title="Database Backup Setup",
                description=f"Found {len(db_servers)} database servers requiring backup",
                effort="low",
                impact="high",
                steps=[
                    "Implement daily database backups",
                    "Configure backup retention policy",
                    "Set up off-site backup replication",
                    "Document restore procedures"
                ]
            ))
        
        return wins


class DocumentationGenerator:
    """Generates client documentation."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.doc_config = config.get("documentation", {})
        self.output_dir = Path(self.doc_config.get("output_dir", "./client_docs"))
        self.output_dir.mkdir(parents=True, exist_ok=True)
    
    def generate(self, profile: ClientProfile) -> Dict[str, Path]:
        """Generate all documentation."""
        outputs = {}
        
        formats = self.doc_config.get("formats", ["markdown", "json"])
        
        if "markdown" in formats:
            outputs["markdown"] = self._generate_markdown(profile)
        
        if "json" in formats:
            outputs["json"] = self._generate_json(profile)
        
        if "html" in formats:
            outputs["html"] = self._generate_html(profile)
        
        return outputs
    
    def _generate_markdown(self, profile: ClientProfile) -> Path:
        """Generate Markdown documentation."""
        filepath = self.output_dir / f"{profile.name.replace(' ', '_')}_onboarding.md"
        
        content = f"""# {profile.name} - Client Onboarding Report

**Generated:** {profile.scan_date}  
**Network Range:** {profile.network_range}  
**Overall Risk Score:** {profile.risk_score}/100

## Executive Summary

{profile.summary}

## Network Overview

**Total Devices Discovered:** {len(profile.devices)}

| Device Type | Count |
|-------------|-------|
"""
        
        # Device type summary
        type_counts = {}
        for device in profile.devices:
            type_counts[device.device_type] = type_counts.get(device.device_type, 0) + 1
        
        for dtype, count in sorted(type_counts.items(), key=lambda x: -x[1]):
            content += f"| {dtype} | {count} |\n"
        
        content += "\n## Device Inventory\n\n"
        content += "| IP Address | Hostname | Type | Services | Risk Score |\n"
        content += "|------------|----------|------|----------|-------------|\n"
        
        for device in sorted(profile.devices, key=lambda x: x.ip):
            services = ", ".join(device.services[:3]) + ("..." if len(device.services) > 3 else "")
            content += f"| {device.ip} | {device.hostname or '-'} | {device.device_type} | {services or '-'} | {device.risk_score} |\n"
        
        content += f"\n## Security Assessment\n\n"
        content += f"**Total Findings:** {len(profile.security_findings)}\n\n"
        
        # Group by severity
        severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for finding in profile.security_findings:
            severity_counts[finding.severity] = severity_counts.get(finding.severity, 0) + 1
        
        content += "| Severity | Count |\n|----------|-------|\n"
        for sev, count in severity_counts.items():
            content += f"| {severity.upper()} | {count} |\n"
        
        content += "\n### Critical & High Priority Findings\n\n"
        
        for finding in [f for f in profile.security_findings if f.severity in ["critical", "high"]]:
            content += f"#### {finding.title}\n\n"
            content += f"- **Severity:** {finding.severity.upper()}\n"
            content += f"- **Device:** {finding.device}\n"
            content += f"- **Description:** {finding.description}\n"
            content += f"- **Recommendation:** {finding.recommendation}\n\n"
        
        content += "## Quick Wins\n\n"
        content += "The following items can be addressed quickly to provide immediate value:\n\n"
        
        for i, win in enumerate(profile.quick_wins, 1):
            content += f"### {i}. {win.title}\n\n"
            content += f"**Category:** {win.category}  \n"
            content += f"**Priority:** {win.priority}  \n"
            content += f"**Effort:** {win.effort}  \n"
            content += f"**Impact:** {win.impact}  \n\n"
            content += f"**Description:** {win.description}\n\n"
            content += "**Steps:**\n"
            for step in win.steps:
                content += f"1. {step}\n"
            content += "\n"
        
        content += "## Recommendations\n\n"
        for i, rec in enumerate(profile.recommendations, 1):
            content += f"{i}. {rec}\n"
        
        content += "\n---\n"
        content += f"*Generated by Client Onboarding Scanner*\n"
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath
    
    def _generate_json(self, profile: ClientProfile) -> Path:
        """Generate JSON documentation."""
        filepath = self.output_dir / f"{profile.name.replace(' ', '_')}_onboarding.json"
        
        data = {
            "client": profile.name,
            "scan_date": profile.scan_date,
            "network_range": profile.network_range,
            "risk_score": profile.risk_score,
            "summary": profile.summary,
            "devices": [asdict(d) for d in profile.devices],
            "security_findings": [asdict(f) for f in profile.security_findings],
            "quick_wins": [asdict(w) for w in profile.quick_wins],
            "recommendations": profile.recommendations
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, default=str)
        
        return filepath
    
    def _generate_html(self, profile: ClientProfile) -> Path:
        """Generate HTML documentation."""
        filepath = self.output_dir / f"{profile.name.replace(' ', '_')}_onboarding.html"
        
        # Simple HTML generation
        content = f"""<!DOCTYPE html>
<html>
<head>
    <title>{profile.name} - Onboarding Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1, h2, h3 {{ color: #333; }}
        table {{ border-collapse: collapse; width: 100%; margin: 20px 0; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #4CAF50; color: white; }}
        .critical {{ color: #d32f2f; }}
        .high {{ color: #f57c00; }}
        .medium {{ color: #fbc02d; }}
        .low {{ color: #388e3c; }}
    </style>
</head>
<body>
    <h1>{profile.name} - Client Onboarding Report</h1>
    <p><strong>Generated:</strong> {profile.scan_date}</p>
    <p><strong>Network Range:</strong> {profile.network_range}</p>
    <p><strong>Risk Score:</strong> {profile.risk_score}/100</p>
    
    <h2>Executive Summary</h2>
    <p>{profile.summary}</p>
    
    <h2>Devices Discovered: {len(profile.devices)}</h2>
    <table>
        <tr><th>IP</th><th>Hostname</th><th>Type</th><th>Services</th></tr>
"""
        
        for device in profile.devices:
            services = ", ".join(device.services[:3])
            content += f"        <tr><td>{device.ip}</td><td>{device.hostname}</td><td>{device.device_type}</td><td>{services}</td></tr>\n"
        
        content += """    </table>
    
    <h2>Security Findings</h2>
    <table>
        <tr><th>Severity</th><th>Title</th><th>Device</th><th>Recommendation</th></tr>
"""
        
        for finding in profile.security_findings:
            content += f"        <tr class=\"{finding.severity}\"><td>{finding.severity.upper()}</td><td>{finding.title}</td><td>{finding.device}</td><td>{finding.recommendation}</td></tr>\n"
        
        content += """    </table>
    
    <h2>Quick Wins</h2>
    <ul>
"""
        
        for win in profile.quick_wins:
            content += f"        <li><strong>{win.title}</strong>: {win.description}</li>\n"
        
        content += """    </ul>
</body>
</html>"""
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return filepath


class AIAnalyzer:
    """AI-powered analysis and recommendations."""
    
    def __init__(self, model: str = "gemma3", temperature: float = 0.3):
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
    
    def generate_summary(self, profile: ClientProfile) -> str:
        """Generate executive summary."""
        if not self._available:
            return self._stub_summary(profile)
        
        prompt = f"""Generate an executive summary for this client onboarding report.

Client: {profile.name}
Devices Found: {len(profile.devices)}
Security Findings: {len(profile.security_findings)}
Risk Score: {profile.risk_score}/100

Device Types: {self._count_device_types(profile.devices)}
Critical Findings: {len([f for f in profile.security_findings if f.severity == 'critical'])}
High Findings: {len([f for f in profile.security_findings if f.severity == 'high'])}

Provide a 2-3 paragraph summary suitable for a non-technical client.
Focus on overall health, key risks, and recommended actions."""

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are an MSP account manager writing client summaries.'},
                    {'role': 'user', 'content': prompt}
                ],
                options={'temperature': self.temperature}
            )
            return response['message']['content']
        except:
            return self._stub_summary(profile)
    
    def generate_recommendations(self, profile: ClientProfile) -> List[str]:
        """Generate prioritized recommendations."""
        if not self._available:
            return self._stub_recommendations(profile)
        
        prompt = f"""Based on this client assessment, provide 5 prioritized recommendations.

Risk Score: {profile.risk_score}/100
Devices: {len(profile.devices)}
Security Findings: {len(profile.security_findings)}

Top Issues:
{json.dumps([{'title': f.title, 'severity': f.severity} for f in profile.security_findings[:5]], indent=2)}

Quick Wins Available: {len(profile.quick_wins)}

Provide actionable recommendations in order of priority."""

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are an IT consultant providing recommendations.'},
                    {'role': 'user', 'content': prompt}
                ],
                options={'temperature': self.temperature}
            )
            
            # Parse recommendations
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
            return self._stub_recommendations(profile)
    
    def _count_device_types(self, devices: List[NetworkDevice]) -> Dict[str, int]:
        """Count devices by type."""
        counts = {}
        for device in devices:
            counts[device.device_type] = counts.get(device.device_type, 0) + 1
        return counts
    
    def _stub_summary(self, profile: ClientProfile) -> str:
        """Generate stub summary."""
        critical = len([f for f in profile.security_findings if f.severity == "critical"])
        high = len([f for f in profile.security_findings if f.severity == "high"])
        
        if profile.risk_score >= 70:
            return f"{profile.name} has a high-risk environment with {critical} critical and {high} high-priority security findings. Immediate attention is required to address security vulnerabilities. We recommend starting with the quick wins identified in this report."
        elif profile.risk_score >= 40:
            return f"{profile.name} has a moderate-risk environment with {len(profile.devices)} devices discovered. While no critical issues were found, there are {high} high-priority items that should be addressed. The quick wins section provides actionable items for immediate improvement."
        else:
            return f"{profile.name} has a low-risk environment with {len(profile.devices)} devices. The network appears well-maintained with minimal security concerns. We recommend implementing the suggested quick wins to further improve the security posture."
    
    def _stub_recommendations(self, profile: ClientProfile) -> List[str]:
        """Generate stub recommendations."""
        recommendations = []
        
        if profile.risk_score >= 70:
            recommendations.append("Address critical security findings immediately")
            recommendations.append("Implement network segmentation")
            recommendations.append("Deploy endpoint protection")
        elif profile.risk_score >= 40:
            recommendations.append("Address high-priority security findings")
            recommendations.append("Implement regular security scanning")
            recommendations.append("Review and update firewall rules")
        else:
            recommendations.append("Continue regular monitoring")
            recommendations.append("Implement suggested quick wins")
        
        recommendations.append("Establish backup and disaster recovery procedures")
        recommendations.append("Document all systems and configurations")
        
        return recommendations


class OnboardingScanner:
    """Main orchestrator for client onboarding."""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
        
        self.scanner = NetworkScanner(self.config)
        self.assessor = SecurityAssessor(self.config)
        self.quick_win_analyzer = QuickWinAnalyzer(self.config)
        self.doc_generator = DocumentationGenerator(self.config)
        self.ai_analyzer = AIAnalyzer(
            model=self.config.get("ai", {}).get("model", "gemma3"),
            temperature=self.config.get("ai", {}).get("temperature", 0.3)
        )
        
        self.console = Console() if RICH_AVAILABLE else None
    
    def _load_config(self) -> Dict:
        """Load configuration."""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        return {"scan": {}, "security": {}, "documentation": {}, "ai": {}}
    
    def scan(self, client_name: str, network_range: str) -> ClientProfile:
        """Run complete onboarding scan."""
        if self.console:
            self.console.print(f"\n[bold blue]🔍 Scanning {client_name}[/bold blue]")
            self.console.print(f"[dim]Network: {network_range}[/dim]\n")
        else:
            print(f"\nScanning {client_name}")
            print(f"Network: {network_range}\n")
        
        # Network discovery
        if self.console:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                task = progress.add_task("Discovering devices...", total=None)
                devices = self.scanner.scan_network(network_range)
        else:
            print("[INFO] Discovering devices...")
            devices = self.scanner.scan_network(network_range)
        
        if self.console:
            self.console.print(f"[green]Found {len(devices)} device(s)[/green]")
        else:
            print(f"[INFO] Found {len(devices)} device(s)")
        
        # Security assessment
        if self.console:
            with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                task = progress.add_task("Assessing security...", total=None)
                findings = []
                for device in devices:
                    device_findings = self.assessor.assess_device(device)
                    findings.extend(device_findings)
                    device.risk_score = self.assessor.calculate_risk_score(device_findings)
        else:
            print("[INFO] Assessing security...")
            findings = []
            for device in devices:
                device_findings = self.assessor.assess_device(device)
                findings.extend(device_findings)
                device.risk_score = self.assessor.calculate_risk_score(device_findings)
        
        if self.console:
            self.console.print(f"[yellow]Found {len(findings)} security finding(s)[/yellow]")
        else:
            print(f"[INFO] Found {len(findings)} security finding(s)")
        
        # Quick wins
        quick_wins = self.quick_win_analyzer.analyze(devices, findings)
        
        # Calculate overall risk
        risk_score = self.assessor.calculate_risk_score(findings)
        
        # Create profile
        profile = ClientProfile(
            name=client_name,
            scan_date=datetime.now().isoformat(),
            network_range=network_range,
            devices=devices,
            security_findings=findings,
            quick_wins=quick_wins,
            risk_score=risk_score,
            summary="",
            recommendations=[]
        )
        
        # AI analysis
        if self.config.get("ai", {}).get("enabled", True):
            if self.console:
                with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
                    task = progress.add_task("Generating AI analysis...", total=None)
                    profile.summary = self.ai_analyzer.generate_summary(profile)
                    profile.recommendations = self.ai_analyzer.generate_recommendations(profile)
            else:
                print("[INFO] Generating AI analysis...")
                profile.summary = self.ai_analyzer.generate_summary(profile)
                profile.recommendations = self.ai_analyzer.generate_recommendations(profile)
        else:
            profile.summary = self.ai_analyzer._stub_summary(profile)
            profile.recommendations = self.ai_analyzer._stub_recommendations(profile)
        
        return profile
    
    def generate_docs(self, profile: ClientProfile) -> Dict[str, Path]:
        """Generate documentation."""
        if self.console:
            self.console.print("\n[bold]Generating documentation...[/bold]")
        else:
            print("\nGenerating documentation...")
        
        outputs = self.doc_generator.generate(profile)
        
        for format_name, filepath in outputs.items():
            if self.console:
                self.console.print(f"  [green]✓ {format_name.upper()}: {filepath}[/green]")
            else:
                print(f"  ✓ {format_name.upper()}: {filepath}")
        
        return outputs
    
    def display_summary(self, profile: ClientProfile):
        """Display scan summary."""
        if self.console:
            self._display_rich_summary(profile)
        else:
            self._display_plain_summary(profile)
    
    def _display_rich_summary(self, profile: ClientProfile):
        """Display summary with rich formatting."""
        self.console.print(Panel.fit(
            f"[bold]{profile.name}[/bold] - Onboarding Summary\n"
            f"Risk Score: {profile.risk_score}/100",
            title="📋 Client Onboarding Scanner"
        ))
        
        # Devices table
        table = Table(title="Discovered Devices")
        table.add_column("IP", style="cyan")
        table.add_column("Type")
        table.add_column("Services")
        table.add_column("Risk", justify="right")
        
        for device in profile.devices[:10]:
            services = ", ".join(device.services[:2]) + ("..." if len(device.services) > 2 else "")
            risk_color = "green" if device.risk_score < 20 else "yellow" if device.risk_score < 50 else "red"
            table.add_row(
                device.ip,
                device.device_type,
                services or "-",
                f"[{risk_color}]{device.risk_score}[/{risk_color}]"
            )
        
        self.console.print(table)
        
        # Security findings
        self.console.print(f"\n[bold]Security Findings: {len(profile.security_findings)}[/bold]")
        
        severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for finding in profile.security_findings:
            severity_counts[finding.severity] = severity_counts.get(finding.severity, 0) + 1
        
        for sev, count in severity_counts.items():
            color = {"critical": "red", "high": "yellow", "medium": "blue", "low": "green"}[sev]
            self.console.print(f"  [{color}]{sev.upper()}: {count}[/{color}]")
        
        # Quick wins
        self.console.print(f"\n[bold]Quick Wins: {len(profile.quick_wins)}[/bold]")
        for win in profile.quick_wins[:5]:
            self.console.print(f"  • {win.title} (Priority: {win.priority}, Effort: {win.effort})")
        
        # Summary
        self.console.print(f"\n[bold]Summary:[/bold]")
        self.console.print(f"  {profile.summary[:200]}...")
    
    def _display_plain_summary(self, profile: ClientProfile):
        """Display summary in plain text."""
        print("\n" + "="*60)
        print(f"{profile.name} - Onboarding Summary")
        print("="*60)
        print(f"Risk Score: {profile.risk_score}/100")
        print(f"Devices Found: {len(profile.devices)}")
        print(f"Security Findings: {len(profile.security_findings)}")
        
        print("\nDevices:")
        for device in profile.devices[:10]:
            services = ", ".join(device.services[:2])
            print(f"  {device.ip} - {device.device_type} - Risk: {device.risk_score}")
        
        print("\nSecurity Findings by Severity:")
        severity_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for finding in profile.security_findings:
            severity_counts[finding.severity] = severity_counts.get(finding.severity, 0) + 1
        
        for sev, count in severity_counts.items():
            print(f"  {sev.upper()}: {count}")
        
        print(f"\nQuick Wins: {len(profile.quick_wins)}")
        for win in profile.quick_wins[:5]:
            print(f"  • {win.title}")
        
        print(f"\nSummary:\n  {profile.summary[:200]}...")


def main():
    parser = argparse.ArgumentParser(
        description='Client Onboarding Scanner - Automated discovery and documentation'
    )
    parser.add_argument('--client', '-c', required=True, help='Client name')
    parser.add_argument('--network', '-n', required=True, help='Network range to scan (e.g., 192.168.1.0/24)')
    parser.add_argument('--config', '-f', default='config.yaml', help='Configuration file')
    parser.add_argument('--output', '-o', choices=['markdown', 'json', 'html', 'all'], default='all',
                       help='Output format')
    parser.add_argument('--no-docs', action='store_true', help='Skip documentation generation')
    
    args = parser.parse_args()
    
    # Initialize scanner
    scanner = OnboardingScanner(config_path=args.config)
    
    # Run scan
    profile = scanner.scan(args.client, args.network)
    
    # Display summary
    scanner.display_summary(profile)
    
    # Generate documentation
    if not args.no_docs:
        scanner.generate_docs(profile)


if __name__ == '__main__':
    main()