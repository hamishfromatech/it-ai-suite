#!/usr/bin/env python3
"""
Proactive Remediation Agent - Detects and automatically fixes common IT issues.

Uses AI to analyze issues and determine appropriate remediation actions.
Supports human-in-the-loop approval for critical changes.
"""

import argparse
import json
import os
import platform
import re
import shlex
import subprocess
import sys
import time
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Any, Callable
import yaml

# Fix Windows console encoding
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

try:
    import psutil
    PSUTIL_AVAILABLE = True
except ImportError:
    PSUTIL_AVAILABLE = False

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.prompt import Confirm, Prompt
    RICH_AVAILABLE = True
except ImportError:
    RICH_AVAILABLE = False

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False


class IssueSeverity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RemediationStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    SUCCESS = "success"
    FAILED = "failed"
    ROLLED_BACK = "rolled_back"
    SKIPPED = "skipped"
    APPROVAL_REQUIRED = "approval_required"


@dataclass
class DetectedIssue:
    """A detected issue requiring remediation."""
    id: str
    name: str
    severity: IssueSeverity
    description: str
    detected_at: str
    metrics: Dict[str, Any] = field(default_factory=dict)
    context: Dict[str, Any] = field(default_factory=dict)
    remediation_attempts: int = 0


@dataclass
class RemediationAction:
    """A remediation action to execute."""
    name: str
    script: str
    safe: bool = True
    requires_approval: bool = False
    timeout: int = 300


@dataclass
class RemediationResult:
    """Result of a remediation action."""
    action: str
    status: RemediationStatus
    output: str = ""
    error: str = ""
    timestamp: str = ""
    rollback_script: Optional[str] = None
    approved_by: Optional[str] = None


@dataclass
class AuditLog:
    """Audit log entry for remediation actions."""
    timestamp: str
    issue_id: str
    action: str
    script: str
    status: str
    output: str
    user: str = "system"
    rollback_available: bool = False


class IssueDetector:
    """Detects issues based on system metrics and checks."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.thresholds = config.get("detection", {}).get("thresholds", {})
        self.services = config.get("detection", {}).get("services", [])
    
    def detect_all(self) -> List[DetectedIssue]:
        """Run all detection checks."""
        issues = []
        
        # System metrics
        issues.extend(self._check_cpu())
        issues.extend(self._check_memory())
        issues.extend(self._check_disk())
        
        # Service checks
        issues.extend(self._check_services())
        
        # Network checks
        issues.extend(self._check_ports())
        
        return issues
    
    def _check_cpu(self) -> List[DetectedIssue]:
        """Check CPU usage."""
        if not PSUTIL_AVAILABLE:
            return []
        
        issues = []
        cpu_percent = psutil.cpu_percent(interval=1)
        
        threshold = self.thresholds.get("cpu_high", 90)
        if cpu_percent > threshold:
            # Find top processes
            top_processes = []
            for proc in sorted(psutil.process_iter(['pid', 'name', 'cpu_percent']), 
                             key=lambda p: p.info['cpu_percent'] or 0, reverse=True)[:5]:
                top_processes.append({
                    "pid": proc.info['pid'],
                    "name": proc.info['name'],
                    "cpu": proc.info['cpu_percent']
                })
            
            issues.append(DetectedIssue(
                id=f"cpu_high_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                name="High CPU Usage",
                severity=IssueSeverity.HIGH,
                description=f"CPU usage at {cpu_percent:.1f}% (threshold: {threshold}%)",
                detected_at=datetime.now().isoformat(),
                metrics={"cpu_percent": cpu_percent},
                context={"top_processes": top_processes}
            ))
        
        return issues
    
    def _check_memory(self) -> List[DetectedIssue]:
        """Check memory usage."""
        if not PSUTIL_AVAILABLE:
            return []
        
        issues = []
        memory = psutil.virtual_memory()
        
        threshold = self.thresholds.get("memory_high", 90)
        if memory.percent > threshold:
            # Find memory-heavy processes
            top_processes = []
            for proc in sorted(psutil.process_iter(['pid', 'name', 'memory_percent']), 
                             key=lambda p: p.info['memory_percent'] or 0, reverse=True)[:5]:
                top_processes.append({
                    "pid": proc.info['pid'],
                    "name": proc.info['name'],
                    "memory": proc.info['memory_percent']
                })
            
            issues.append(DetectedIssue(
                id=f"memory_high_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                name="High Memory Usage",
                severity=IssueSeverity.HIGH,
                description=f"Memory usage at {memory.percent:.1f}% (threshold: {threshold}%)",
                detected_at=datetime.now().isoformat(),
                metrics={"memory_percent": memory.percent, "available_gb": memory.available / (1024**3)},
                context={"top_processes": top_processes}
            ))
        
        return issues
    
    def _check_disk(self) -> List[DetectedIssue]:
        """Check disk usage."""
        if not PSUTIL_AVAILABLE:
            return []
        
        issues = []
        
        for partition in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                
                critical_threshold = self.thresholds.get("disk_critical", 95)
                warning_threshold = self.thresholds.get("disk_warning", 85)
                
                if usage.percent > critical_threshold:
                    issues.append(DetectedIssue(
                        id=f"disk_critical_{partition.mountpoint.replace('/', '_')}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                        name="Disk Space Critical",
                        severity=IssueSeverity.CRITICAL,
                        description=f"Disk {partition.mountpoint} at {usage.percent:.1f}% (critical threshold: {critical_threshold}%)",
                        detected_at=datetime.now().isoformat(),
                        metrics={
                            "disk_percent": usage.percent,
                            "free_gb": usage.free / (1024**3),
                            "total_gb": usage.total / (1024**3),
                            "mountpoint": partition.mountpoint
                        }
                    ))
                elif usage.percent > warning_threshold:
                    issues.append(DetectedIssue(
                        id=f"disk_warning_{partition.mountpoint.replace('/', '_')}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                        name="Disk Space Warning",
                        severity=IssueSeverity.MEDIUM,
                        description=f"Disk {partition.mountpoint} at {usage.percent:.1f}% (warning threshold: {warning_threshold}%)",
                        detected_at=datetime.now().isoformat(),
                        metrics={
                            "disk_percent": usage.percent,
                            "free_gb": usage.free / (1024**3),
                            "total_gb": usage.total / (1024**3),
                            "mountpoint": partition.mountpoint
                        }
                    ))
            except PermissionError:
                continue
        
        return issues
    
    def _check_services(self) -> List[DetectedIssue]:
        """Check if required services are running."""
        if not PSUTIL_AVAILABLE or sys.platform == 'win32':
            # Windows service checking is different
            return self._check_services_windows()
        
        issues = []
        
        for service_config in self.services:
            service_name = service_config.get("name")
            is_critical = service_config.get("critical", False)
            
            try:
                # Check service status using systemctl
                result = subprocess.run(
                    ["systemctl", "is-active", service_name],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                status = result.stdout.strip()
                
                if status != "active":
                    issues.append(DetectedIssue(
                        id=f"service_down_{service_name}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                        name="Service Not Running",
                        severity=IssueSeverity.CRITICAL if is_critical else IssueSeverity.HIGH,
                        description=f"Service '{service_name}' is {status}",
                        detected_at=datetime.now().isoformat(),
                        metrics={"service_name": service_name, "status": status},
                        context={"critical": is_critical}
                    ))
            except Exception as e:
                # Service check failed, might not exist
                pass
        
        return issues
    
    def _check_services_windows(self) -> List[DetectedIssue]:
        """Check Windows services."""
        issues = []
        
        for service_config in self.services:
            service_name = service_config.get("name")
            is_critical = service_config.get("critical", False)
            
            try:
                result = subprocess.run(
                    ["sc", "query", service_name],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                
                if "RUNNING" not in result.stdout:
                    issues.append(DetectedIssue(
                        id=f"service_down_{service_name}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
                        name="Service Not Running",
                        severity=IssueSeverity.CRITICAL if is_critical else IssueSeverity.HIGH,
                        description=f"Service '{service_name}' is not running",
                        detected_at=datetime.now().isoformat(),
                        metrics={"service_name": service_name, "status": "stopped"},
                        context={"critical": is_critical}
                    ))
            except:
                pass
        
        return issues
    
    def _check_ports(self) -> List[DetectedIssue]:
        """Check if required ports are accessible."""
        # Placeholder for port checking
        return []


class RemediationEngine:
    """Executes remediation actions with safety checks."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.remediation_config = config.get("remediation", {})
        self.safety_config = config.get("safety", {})
        self.audit_log_path = Path(self.remediation_config.get("audit_log", "./remediation_audit.log"))
        self.audit_log_path.parent.mkdir(parents=True, exist_ok=True)
        
        self.auto_remediate = self.remediation_config.get("auto_remediate", True)
        self.human_in_loop = self.remediation_config.get("human_in_the_loop", True)
        self.max_attempts = self.remediation_config.get("max_attempts", 3)
        self.cooldown = self.remediation_config.get("cooldown", 60)
        
        self.blacklist = self.safety_config.get("blacklist", [])
        self.critical_services = self.safety_config.get("critical_services", [])
    
    def can_remediate(self, issue: DetectedIssue, action: RemediationAction) -> tuple:
        """Check if remediation is allowed."""
        # Check if auto-remediation is enabled
        if not self.auto_remediate:
            return False, "Auto-remediation disabled"
        
        # Check attempt limit
        if issue.remediation_attempts >= self.max_attempts:
            return False, f"Max attempts ({self.max_attempts}) reached"
        
        # Check blacklist
        for blacklisted in self.blacklist:
            if blacklisted in action.script:
                return False, f"Script contains blacklisted command: {blacklisted}"
        
        # Check if approval required
        if action.requires_approval and self.human_in_loop:
            return False, "Requires human approval"
        
        return True, "Approved"
    
    def execute_action(self, action: RemediationAction, issue: DetectedIssue, 
                       dry_run: bool = False) -> RemediationResult:
        """Execute a remediation action."""
        timestamp = datetime.now().isoformat()
        
        # Safety check
        can_run, reason = self.can_remediate(issue, action)
        
        if not can_run:
            return RemediationResult(
                action=action.name,
                status=RemediationStatus.SKIPPED,
                error=reason,
                timestamp=timestamp
            )
        
        if dry_run:
            return RemediationResult(
                action=action.name,
                status=RemediationStatus.SKIPPED,
                output=f"[DRY RUN] Would execute: {action.script}",
                timestamp=timestamp
            )
        
        # Execute script
        try:
            # Replace placeholders
            script = self._fill_placeholders(action.script, issue)
            
            # Run script
            result = subprocess.run(
                shlex.split(script) if sys.platform != 'win32' else script,
                capture_output=True,
                text=True,
                timeout=action.timeout
            )
            
            status = RemediationStatus.SUCCESS if result.returncode == 0 else RemediationStatus.FAILED
            
            # Log to audit
            self._log_audit(issue, action, status, result.stdout + result.stderr)
            
            return RemediationResult(
                action=action.name,
                status=status,
                output=result.stdout,
                error=result.stderr if result.returncode != 0 else "",
                timestamp=timestamp
            )
            
        except subprocess.TimeoutExpired:
            return RemediationResult(
                action=action.name,
                status=RemediationStatus.FAILED,
                error=f"Script timed out after {action.timeout} seconds",
                timestamp=timestamp
            )
        except Exception as e:
            return RemediationResult(
                action=action.name,
                status=RemediationStatus.FAILED,
                error=str(e),
                timestamp=timestamp
            )
    
    def _fill_placeholders(self, script: str, issue: DetectedIssue) -> str:
        """Fill placeholders in script with issue context."""
        # Replace common placeholders
        script = script.replace("{{service_name}}", issue.context.get("service_name", ""))
        script = script.replace("{{process_name}}", issue.context.get("process_name", ""))
        script = script.replace("{{pid}}", str(issue.context.get("pid", "")))
        script = script.replace("{{port}}", str(issue.context.get("port", "")))
        script = script.replace("{{mountpoint}}", issue.metrics.get("mountpoint", "/"))
        
        return script
    
    def _log_audit(self, issue: DetectedIssue, action: RemediationAction, 
                   status: RemediationStatus, output: str):
        """Log remediation action to audit log."""
        entry = AuditLog(
            timestamp=datetime.now().isoformat(),
            issue_id=issue.id,
            action=action.name,
            script=action.script,
            status=status.value,
            output=output[:1000],  # Truncate long output
            user="system",
            rollback_available=bool(action.rollback_script)
        )
        
        with open(self.audit_log_path, 'a') as f:
            f.write(json.dumps(asdict(entry)) + "\n")
    
    def get_remediation_actions(self, issue: DetectedIssue) -> List[RemediationAction]:
        """Get remediation actions for an issue."""
        actions = []
        
        issue_definitions = self.config.get("issues", {})
        
        # Match issue to definition
        for issue_type, definition in issue_definitions.items():
            if issue.name == definition.get("name"):
                for action_def in definition.get("remediation", []):
                    actions.append(RemediationAction(
                        name=action_def.get("name", "unknown"),
                        script=action_def.get("script", ""),
                        safe=action_def.get("safe", True),
                        requires_approval=action_def.get("requires_approval", False),
                        timeout=action_def.get("timeout", 300)
                    ))
                break
        
        return actions


class AIAnalyzer:
    """AI-powered issue analysis and remediation suggestions."""
    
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
    
    def analyze_issue(self, issue: DetectedIssue) -> Dict[str, Any]:
        """Analyze an issue and suggest remediation."""
        if not self._available:
            return self._stub_analysis(issue)
        
        prompt = f"""Analyze this IT issue and suggest remediation steps.

Issue: {issue.name}
Severity: {issue.severity.value}
Description: {issue.description}
Metrics: {json.dumps(issue.metrics, indent=2)}
Context: {json.dumps(issue.context, indent=2)}

Provide:
1. Root cause analysis
2. Immediate remediation steps (safe to execute automatically)
3. Long-term prevention measures
4. Risk level of each remediation step

Respond in JSON format:
{{
    "root_cause": "...",
    "immediate_actions": ["step1", "step2"],
    "prevention": ["measure1", "measure2"],
    "risks": {{"step": "risk_level"}}
}}"""

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are an IT operations expert. Provide actionable remediation advice.'},
                    {'role': 'user', 'content': prompt}
                ],
                options={'temperature': self.temperature}
            )
            
            content = response['message']['content']
            
            # Try to parse JSON
            try:
                # Extract JSON from response
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            except:
                pass
            
            return {
                "root_cause": content,
                "immediate_actions": [],
                "prevention": [],
                "risks": {}
            }
            
        except Exception as e:
            return self._stub_analysis(issue)
    
    def _stub_analysis(self, issue: DetectedIssue) -> Dict[str, Any]:
        """Provide stub analysis when AI is unavailable."""
        analyses = {
            "High CPU Usage": {
                "root_cause": "Runaway process or resource-intensive task",
                "immediate_actions": [
                    "Identify top CPU-consuming processes",
                    "Kill or restart runaway process",
                    "Check for infinite loops or stuck threads"
                ],
                "prevention": [
                    "Set process limits with ulimit",
                    "Monitor CPU trends",
                    "Implement auto-scaling"
                ],
                "risks": {"kill_process": "medium"}
            },
            "High Memory Usage": {
                "root_cause": "Memory leak or insufficient RAM",
                "immediate_actions": [
                    "Clear system cache",
                    "Restart memory-heavy services",
                    "Identify and fix memory leaks"
                ],
                "prevention": [
                    "Add more RAM",
                    "Implement memory limits",
                    "Regular service restarts"
                ],
                "risks": {"restart_service": "medium"}
            },
            "Disk Space Critical": {
                "root_cause": "Log files, temp files, or package cache filling disk",
                "immediate_actions": [
                    "Clear temp files",
                    "Rotate/compress logs",
                    "Remove old package cache"
                ],
                "prevention": [
                    "Set up log rotation",
                    "Implement disk monitoring",
                    "Schedule regular cleanup"
                ],
                "risks": {"clear_files": "low"}
            },
            "Service Not Running": {
                "root_cause": "Service crashed or was stopped",
                "immediate_actions": [
                    "Start the service",
                    "Check service logs for errors",
                    "Verify dependencies"
                ],
                "prevention": [
                    "Enable service auto-restart",
                    "Monitor service health",
                    "Set up alerts"
                ],
                "risks": {"restart_service": "low"}
            }
        }
        
        return analyses.get(issue.name, {
            "root_cause": "Unknown issue",
            "immediate_actions": ["Investigate manually"],
            "prevention": ["Monitor for recurrence"],
            "risks": {}
        })


class ProactiveRemediationAgent:
    """Main agent that orchestrates detection and remediation."""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
        
        self.detector = IssueDetector(self.config)
        self.engine = RemediationEngine(self.config)
        self.analyzer = AIAnalyzer(
            model=self.config.get("ai", {}).get("model", "gemma3"),
            temperature=self.config.get("ai", {}).get("temperature", 0.2)
        )
        
        self.console = Console() if RICH_AVAILABLE else None
    
    def _load_config(self) -> Dict:
        """Load configuration."""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        return {"detection": {}, "remediation": {}, "issues": {}, "ai": {}, "safety": {}}
    
    def scan(self) -> List[DetectedIssue]:
        """Scan for issues."""
        if self.console:
            self.console.print("[bold blue]Scanning for issues...[/bold blue]")
        else:
            print("[INFO] Scanning for issues...")
        
        issues = self.detector.detect_all()
        
        if self.console:
            self.console.print(f"[green]Found {len(issues)} issue(s)[/green]")
        else:
            print(f"[INFO] Found {len(issues)} issue(s)")
        
        return issues
    
    def remediate(self, issues: List[DetectedIssue], dry_run: bool = False,
                  interactive: bool = False) -> List[Dict[str, Any]]:
        """Attempt to remediate issues."""
        results = []
        
        for issue in issues:
            if self.console:
                self.console.print(f"\n[bold]Processing: {issue.name}[/bold]")
                self.console.print(f"  Severity: {issue.severity.value}")
                self.console.print(f"  Description: {issue.description}")
            else:
                print(f"\n{'='*60}")
                print(f"Issue: {issue.name}")
                print(f"Severity: {issue.severity.value}")
                print(f"Description: {issue.description}")
            
            # Get AI analysis
            if self.config.get("ai", {}).get("enabled", True):
                if self.console:
                    self.console.print("\n[cyan]AI Analysis:[/cyan]")
                else:
                    print("\nAI Analysis:")
                
                analysis = self.analyzer.analyze_issue(issue)
                
                if self.console:
                    self.console.print(f"  Root Cause: {analysis.get('root_cause', 'Unknown')}")
                    if analysis.get('immediate_actions'):
                        self.console.print("  Immediate Actions:")
                        for action in analysis['immediate_actions']:
                            self.console.print(f"    - {action}")
                else:
                    print(f"  Root Cause: {analysis.get('root_cause', 'Unknown')}")
                    if analysis.get('immediate_actions'):
                        print("  Immediate Actions:")
                        for action in analysis['immediate_actions']:
                            print(f"    - {action}")
            
            # Get remediation actions
            actions = self.engine.get_remediation_actions(issue)
            
            if not actions:
                if self.console:
                    self.console.print("[yellow]No automated remediation available[/yellow]")
                else:
                    print("No automated remediation available")
                results.append({
                    "issue": issue.id,
                    "status": "no_remediation",
                    "actions": []
                })
                continue
            
            # Execute actions
            action_results = []
            for action in actions:
                if self.console:
                    self.console.print(f"\n[cyan]Action: {action.name}[/cyan]")
                    self.console.print(f"  Script: {action.script}")
                    self.console.print(f"  Safe: {action.safe}, Requires Approval: {action.requires_approval}")
                else:
                    print(f"\nAction: {action.name}")
                    print(f"  Script: {action.script}")
                    print(f"  Safe: {action.safe}, Requires Approval: {action.requires_approval}")
                
                # Check if approval needed
                if action.requires_approval and interactive:
                    if self.console:
                        proceed = Confirm.ask("Execute this action?")
                    else:
                        proceed = input("Execute this action? (y/n): ").lower() == 'y'
                    
                    if not proceed:
                        action_results.append({
                            "action": action.name,
                            "status": "skipped",
                            "reason": "User declined"
                        })
                        continue
                
                # Execute
                result = self.engine.execute_action(action, issue, dry_run=dry_run)
                
                action_results.append({
                    "action": action.name,
                    "status": result.status.value,
                    "output": result.output[:500] if result.output else "",
                    "error": result.error
                })
                
                if self.console:
                    if result.status == RemediationStatus.SUCCESS:
                        self.console.print(f"  [green]✓ Success[/green]")
                    elif result.status == RemediationStatus.SKIPPED:
                        self.console.print(f"  [yellow]⊘ Skipped: {result.error}[/yellow]")
                    else:
                        self.console.print(f"  [red]✗ Failed: {result.error}[/red]")
                else:
                    if result.status == RemediationStatus.SUCCESS:
                        print(f"  ✓ Success")
                    elif result.status == RemediationStatus.SKIPPED:
                        print(f"  ⊘ Skipped: {result.error}")
                    else:
                        print(f"  ✗ Failed: {result.error}")
                
                # Stop on failure unless safe action
                if result.status == RemediationStatus.FAILED and not action.safe:
                    break
            
            results.append({
                "issue": issue.id,
                "name": issue.name,
                "severity": issue.severity.value,
                "actions": action_results
            })
        
        return results
    
    def run(self, dry_run: bool = False, interactive: bool = False) -> Dict[str, Any]:
        """Run full detection and remediation cycle."""
        start_time = datetime.now()
        
        # Scan
        issues = self.scan()
        
        if not issues:
            return {
                "status": "healthy",
                "issues_found": 0,
                "timestamp": start_time.isoformat()
            }
        
        # Remediate
        results = self.remediate(issues, dry_run=dry_run, interactive=interactive)
        
        return {
            "status": "issues_found",
            "issues_found": len(issues),
            "remediation_results": results,
            "timestamp": start_time.isoformat()
        }
    
    def display_summary(self, results: Dict[str, Any]):
        """Display summary of results."""
        if self.console:
            self.console.print("\n" + "="*60)
            self.console.print(Panel.fit(
                "[bold]Remediation Summary[/bold]",
                title="🔧 Proactive Remediation Agent"
            ))
            
            if results["status"] == "healthy":
                self.console.print("[green]✓ No issues detected[/green]")
            else:
                self.console.print(f"[yellow]Issues Found: {results['issues_found']}[/yellow]")
                
                for result in results.get("remediation_results", []):
                    self.console.print(f"\n[bold]{result['name']}[/bold] ({result['severity']})")
                    
                    for action in result.get("actions", []):
                        status_color = "green" if action["status"] == "success" else "yellow" if action["status"] == "skipped" else "red"
                        self.console.print(f"  [{status_color}]{action['action']}: {action['status']}[/{status_color}]")
        else:
            print("\n" + "="*60)
            print("Remediation Summary")
            print("="*60)
            
            if results["status"] == "healthy":
                print("✓ No issues detected")
            else:
                print(f"Issues Found: {results['issues_found']}")
                
                for result in results.get("remediation_results", []):
                    print(f"\n{result['name']} ({result['severity']})")
                    
                    for action in result.get("actions", []):
                        print(f"  {action['action']}: {action['status']}")


def main():
    parser = argparse.ArgumentParser(
        description='Proactive Remediation Agent - Detects and fixes common IT issues'
    )
    parser.add_argument('--scan', '-s', action='store_true', help='Scan for issues only')
    parser.add_argument('--remediate', '-r', action='store_true', help='Attempt remediation')
    parser.add_argument('--dry-run', '-d', action='store_true', help='Show what would be done without executing')
    parser.add_argument('--interactive', '-i', action='store_true', help='Require approval for each action')
    parser.add_argument('--config', '-c', default='config.yaml', help='Configuration file')
    parser.add_argument('--daemon', action='store_true', help='Run as daemon (continuous monitoring)')
    
    args = parser.parse_args()
    
    # Initialize agent
    agent = ProactiveRemediationAgent(config_path=args.config)
    
    if args.scan:
        # Scan only
        issues = agent.scan()
        for issue in issues:
            if agent.console:
                agent.console.print(f"\n[bold]{issue.name}[/bold]")
                agent.console.print(f"  Severity: {issue.severity.value}")
                agent.console.print(f"  Description: {issue.description}")
            else:
                print(f"\n{issue.name}")
                print(f"  Severity: {issue.severity.value}")
                print(f"  Description: {issue.description}")
    
    elif args.daemon:
        # Continuous monitoring
        interval = agent.config.get("detection", {}).get("check_interval", 300)
        print(f"Starting daemon mode (checking every {interval} seconds)...")
        
        while True:
            try:
                results = agent.run(dry_run=args.dry_run, interactive=args.interactive)
                agent.display_summary(results)
                time.sleep(interval)
            except KeyboardInterrupt:
                print("\nStopping daemon...")
                break
    
    else:
        # Default: scan and optionally remediate
        results = agent.run(dry_run=args.dry_run, interactive=args.interactive or not args.remediate)
        agent.display_summary(results)


if __name__ == '__main__':
    main()
