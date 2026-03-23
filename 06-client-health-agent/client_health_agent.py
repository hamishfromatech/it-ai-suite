#!/usr/bin/env python3
"""
Client Health Agent - AI-powered orchestrator for MSP tools.

Orchestrates all existing tools and generates consolidated client health reports.
"""

import argparse
import json
import os
import subprocess
import sys
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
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


@dataclass
class HealthScore:
    """Health score breakdown."""
    overall: float
    log_anomalies: float
    network_anomalies: float
    system_metrics: float
    open_tickets: float
    grade: str


@dataclass
class Anomaly:
    """Detected anomaly."""
    source: str
    severity: str
    message: str
    timestamp: str
    details: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ClientReport:
    """Complete client health report."""
    client_name: str
    client_id: str
    timestamp: str
    health_score: HealthScore
    anomalies: List[Anomaly]
    metrics: Dict[str, Any]
    recommendations: List[str]
    action_items: List[Dict[str, Any]]
    trends: Dict[str, Any]


class ToolRunner:
    """Executes MSP tools and collects results."""
    
    def __init__(self, tools_config: Dict[str, str], base_path: Path):
        self.tools = tools_config
        self.base_path = base_path
        
    def run_tool(self, tool_name: str, args: List[str] = None) -> Dict[str, Any]:
        """Run a tool and return parsed results."""
        if tool_name not in self.tools:
            return {"error": f"Unknown tool: {tool_name}"}
        
        tool_path = self.base_path / self.tools[tool_name]
        if not tool_path.exists():
            return {"error": f"Tool not found: {tool_path}"}
        
        cmd = ["uv", "run", str(tool_path)]
        if args:
            cmd.extend(args)
        
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                cwd=str(tool_path.parent)
            )
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "returncode": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {"error": "Tool execution timed out"}
        except Exception as e:
            return {"error": str(e)}
    
    def run_log_analyzer(self, log_file: str) -> Dict[str, Any]:
        """Run log analyzer on a file."""
        result = self.run_tool("log_analyzer", ["--log-file", log_file])
        return self._parse_log_results(result)
    
    def run_network_monitor(self, target: str, baseline: bool = False) -> Dict[str, Any]:
        """Run network monitor scan."""
        args = ["--target", target]
        if baseline:
            args.append("--baseline")
        result = self.run_tool("network_monitor", args)
        return self._parse_network_results(result)
    
    def run_aiops_dashboard(self) -> Dict[str, Any]:
        """Collect system metrics."""
        result = self.run_tool("aiops_dashboard", ["--collect"])
        return self._parse_metrics_results(result)
    
    def _parse_log_results(self, result: Dict) -> Dict[str, Any]:
        """Parse log analyzer output."""
        if result.get("error"):
            return {"anomalies": [], "error": result["error"]}
        
        # Parse stdout for anomalies
        anomalies = []
        stdout = result.get("stdout", "")
        
        for line in stdout.split("\n"):
            if "anomaly" in line.lower() or "error" in line.lower():
                anomalies.append({
                    "source": "log_analyzer",
                    "message": line.strip(),
                    "severity": "medium"
                })
        
        return {"anomalies": anomalies, "raw": stdout}
    
    def _parse_network_results(self, result: Dict) -> Dict[str, Any]:
        """Parse network monitor output."""
        if result.get("error"):
            return {"devices": [], "anomalies": [], "error": result["error"]}
        
        devices = []
        anomalies = []
        stdout = result.get("stdout", "")
        
        for line in stdout.split("\n"):
            if "host" in line.lower() or "device" in line.lower():
                devices.append(line.strip())
            if "anomaly" in line.lower() or "alert" in line.lower():
                anomalies.append({
                    "source": "network_monitor",
                    "message": line.strip(),
                    "severity": "high"
                })
        
        return {"devices": devices, "anomalies": anomalies, "raw": stdout}
    
    def _parse_metrics_results(self, result: Dict) -> Dict[str, Any]:
        """Parse metrics output."""
        if result.get("error"):
            return {"metrics": {}, "error": result["error"]}
        
        metrics = {}
        stdout = result.get("stdout", "")
        
        # Parse CPU, Memory, Disk from output
        for line in stdout.split("\n"):
            if "CPU:" in line:
                try:
                    metrics["cpu"] = float(line.split(":")[1].strip().replace("%", ""))
                except:
                    pass
            elif "Memory:" in line:
                try:
                    metrics["memory"] = float(line.split(":")[1].strip().split("%")[0].strip())
                except:
                    pass
            elif "Disk:" in line:
                try:
                    metrics["disk"] = float(line.split(":")[1].strip().replace("%", ""))
                except:
                    pass
        
        return {"metrics": metrics, "raw": stdout}


class HealthAnalyzer:
    """Analyzes health data and generates scores."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.scoring = config.get("scoring", {})
        self.thresholds = config.get("reporting", {}).get("thresholds", {})
    
    def calculate_health_score(self, data: Dict[str, Any]) -> HealthScore:
        """Calculate overall health score from collected data."""
        
        # Log anomaly score (0-100, higher is better)
        log_score = self._score_log_anomalies(data.get("log_anomalies", []))
        
        # Network anomaly score
        network_score = self._score_network_anomalies(data.get("network_anomalies", []))
        
        # System metrics score
        metrics_score = self._score_metrics(data.get("metrics", {}))
        
        # Open tickets score (placeholder)
        tickets_score = 100.0
        
        # Weighted average
        weights = self.scoring.get("log_anomalies", {}).get("weight", 0.2)
        weights_dict = {
            "log_anomalies": self.scoring.get("log_anomalies", {}).get("weight", 0.2),
            "network_anomalies": self.scoring.get("network_anomalies", {}).get("weight", 0.25),
            "system_metrics": self.scoring.get("system_metrics", {}).get("weight", 0.35),
            "open_tickets": self.scoring.get("open_tickets", {}).get("weight", 0.2)
        }
        
        overall = (
            log_score * weights_dict["log_anomalies"] +
            network_score * weights_dict["network_anomalies"] +
            metrics_score * weights_dict["system_metrics"] +
            tickets_score * weights_dict["open_tickets"]
        )
        
        # Assign grade
        grade = self._score_to_grade(overall)
        
        return HealthScore(
            overall=round(overall, 1),
            log_anomalies=round(log_score, 1),
            network_anomalies=round(network_score, 1),
            system_metrics=round(metrics_score, 1),
            open_tickets=round(tickets_score, 1),
            grade=grade
        )
    
    def _score_log_anomalies(self, anomalies: List[Dict]) -> float:
        """Score based on log anomalies."""
        if not anomalies:
            return 100.0
        
        score = 100.0
        for anomaly in anomalies:
            severity = anomaly.get("severity", "medium")
            if severity == "critical":
                score -= 15
            elif severity == "high":
                score -= 10
            elif severity == "medium":
                score -= 5
            else:
                score -= 2
        
        return max(0, score)
    
    def _score_network_anomalies(self, anomalies: List[Dict]) -> float:
        """Score based on network anomalies."""
        if not anomalies:
            return 100.0
        
        score = 100.0
        for anomaly in anomalies:
            severity = anomaly.get("severity", "medium")
            if severity == "critical":
                score -= 20
            elif severity == "high":
                score -= 15
            else:
                score -= 10
        
        return max(0, score)
    
    def _score_metrics(self, metrics: Dict[str, float]) -> float:
        """Score based on system metrics."""
        if not metrics:
            return 100.0
        
        score = 100.0
        
        # CPU score
        cpu = metrics.get("cpu", 0)
        if cpu > self.thresholds.get("cpu_critical", 90):
            score -= 30
        elif cpu > self.thresholds.get("cpu_warning", 75):
            score -= 15
        
        # Memory score
        memory = metrics.get("memory", 0)
        if memory > self.thresholds.get("memory_critical", 90):
            score -= 25
        elif memory > self.thresholds.get("memory_warning", 80):
            score -= 10
        
        # Disk score
        disk = metrics.get("disk", 0)
        if disk > self.thresholds.get("disk_critical", 95):
            score -= 35
        elif disk > self.thresholds.get("disk_warning", 85):
            score -= 20
        
        return max(0, score)
    
    def _score_to_grade(self, score: float) -> str:
        """Convert numeric score to letter grade."""
        if score >= 95:
            return "A+"
        elif score >= 90:
            return "A"
        elif score >= 85:
            return "B+"
        elif score >= 80:
            return "B"
        elif score >= 75:
            return "C+"
        elif score >= 70:
            return "C"
        elif score >= 65:
            return "D+"
        elif score >= 60:
            return "D"
        else:
            return "F"


class AIReporter:
    """Generates AI-powered reports and recommendations."""
    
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
    
    def generate_summary(self, report: ClientReport) -> str:
        """Generate executive summary using AI."""
        if not self._available:
            return self._generate_stub_summary(report)
        
        prompt = self._create_summary_prompt(report)
        
        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are an MSP health report analyst. Provide concise, actionable summaries.'},
                    {'role': 'user', 'content': prompt}
                ],
                options={'temperature': self.temperature}
            )
            return response['message']['content']
        except Exception as e:
            return self._generate_stub_summary(report)
    
    def generate_recommendations(self, report: ClientReport) -> List[str]:
        """Generate prioritized recommendations."""
        if not self._available:
            return self._generate_stub_recommendations(report)
        
        prompt = f"""Based on this client health report, provide 3-5 prioritized recommendations.

Client: {report.client_name}
Health Score: {report.health_score.overall}/100 (Grade: {report.health_score.grade})

Anomalies Detected: {len(report.anomalies)}
- Log Anomalies Score: {report.health_score.log_anomalies}
- Network Anomalies Score: {report.health_score.network_anomalies}
- System Metrics Score: {report.health_score.system_metrics}

Current Metrics:
{json.dumps(report.metrics, indent=2)}

Top Issues:
{json.dumps([a.message for a in report.anomalies[:5]], indent=2)}

Provide recommendations in order of priority. Format as a numbered list."""

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are an MSP technical advisor.'},
                    {'role': 'user', 'content': prompt}
                ],
                options={'temperature': self.temperature}
            )
            
            # Parse recommendations from response
            content = response['message']['content']
            recommendations = []
            for line in content.split('\n'):
                line = line.strip()
                if line and (line[0].isdigit() or line.startswith('-')):
                    # Remove numbering
                    rec = line.lstrip('0123456789.-) ').strip()
                    if rec:
                        recommendations.append(rec)
            
            return recommendations[:5]
        except:
            return self._generate_stub_recommendations(report)
    
    def _create_summary_prompt(self, report: ClientReport) -> str:
        """Create prompt for summary generation."""
        return f"""Generate a brief executive summary for this client health report.

Client: {report.client_name}
Overall Health Score: {report.health_score.overall}/100 (Grade: {report.health_score.grade})

Component Scores:
- Log Analysis: {report.health_score.log_anomalies}/100
- Network Health: {report.health_score.network_anomalies}/100
- System Metrics: {report.health_score.system_metrics}/100

Anomalies Detected: {len(report.anomalies)}
Critical: {sum(1 for a in report.anomalies if a.severity == 'critical')}
High: {sum(1 for a in report.anomalies if a.severity == 'high')}
Medium: {sum(1 for a in report.anomalies if a.severity == 'medium')}

Current Metrics:
{json.dumps(report.metrics, indent=2)}

Provide a 2-3 sentence summary suitable for a non-technical client."""
    
    def _generate_stub_summary(self, report: ClientReport) -> str:
        """Generate summary without AI."""
        grade = report.health_score.grade
        score = report.health_score.overall
        
        if score >= 90:
            status = "excellent health with no critical issues"
        elif score >= 80:
            status = "good health with minor issues to address"
        elif score >= 70:
            status = "fair health with several issues requiring attention"
        else:
            status = "poor health with critical issues requiring immediate action"
        
        return f"{report.client_name} is in {status} (Score: {score}/100, Grade: {grade}). {len(report.anomalies)} anomalies detected."
    
    def _generate_stub_recommendations(self, report: ClientReport) -> List[str]:
        """Generate recommendations without AI."""
        recommendations = []
        
        # Based on metrics
        if report.metrics.get("disk", 0) > 85:
            recommendations.append("Address disk space issue - cleanup or expand storage")
        if report.metrics.get("memory", 0) > 80:
            recommendations.append("Monitor memory usage - consider adding RAM")
        if report.metrics.get("cpu", 0) > 75:
            recommendations.append("Investigate high CPU usage - check for runaway processes")
        
        # Based on anomalies
        critical = [a for a in report.anomalies if a.severity == "critical"]
        if critical:
            recommendations.append(f"Address {len(critical)} critical anomaly(ies) immediately")
        
        high = [a for a in report.anomalies if a.severity == "high"]
        if high:
            recommendations.append(f"Review {len(high)} high-priority issues within 24 hours")
        
        if not recommendations:
            recommendations.append("Continue regular monitoring - no immediate actions required")
        
        return recommendations


class ClientHealthAgent:
    """Main orchestrator for client health monitoring."""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
        self.base_path = self.config_path.parent.parent
        
        self.tool_runner = ToolRunner(
            self.config.get("tools", {}),
            self.base_path
        )
        self.analyzer = HealthAnalyzer(self.config)
        self.reporter = AIReporter(
            model=self.config.get("ai", {}).get("model", "gemma3"),
            temperature=self.config.get("ai", {}).get("temperature", 0.3)
        )
        
        self.reports_dir = Path(self.config.get("reporting", {}).get("output_dir", "./reports"))
        self.reports_dir.mkdir(exist_ok=True)
    
    def _load_config(self) -> Dict:
        """Load configuration file."""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        return {"clients": [], "tools": {}, "ai": {}, "reporting": {}}
    
    def run_health_check(self, client_id: str = None) -> ClientReport:
        """Run a complete health check for a client."""
        # Find client config
        client = None
        for c in self.config.get("clients", []):
            if client_id is None or c.get("id") == client_id:
                client = c
                break
        
        if not client:
            client = {"name": "Default Client", "id": "default", "network": "127.0.0.1"}
        
        print(f"\n[INFO] Running health check for: {client['name']}")
        
        # Collect data from all tools
        collected_data = {
            "log_anomalies": [],
            "network_anomalies": [],
            "metrics": {},
            "devices": []
        }
        
        # Run log analyzer if log path provided
        log_path = client.get("log_path")
        if log_path and Path(log_path).exists():
            print("[INFO] Running log analyzer...")
            result = self.tool_runner.run_log_analyzer(log_path)
            collected_data["log_anomalies"].extend(result.get("anomalies", []))
        
        # Run network monitor if network provided
        network = client.get("network")
        if network:
            print("[INFO] Running network monitor...")
            result = self.tool_runner.run_network_monitor(network)
            collected_data["network_anomalies"].extend(result.get("anomalies", []))
            collected_data["devices"].extend(result.get("devices", []))
        
        # Collect system metrics
        print("[INFO] Collecting system metrics...")
        result = self.tool_runner.run_aiops_dashboard()
        collected_data["metrics"] = result.get("metrics", {})
        
        # Calculate health score
        print("[INFO] Calculating health score...")
        health_score = self.analyzer.calculate_health_score(collected_data)
        
        # Create anomalies list
        anomalies = []
        for a in collected_data["log_anomalies"]:
            anomalies.append(Anomaly(
                source="log_analyzer",
                severity=a.get("severity", "medium"),
                message=a.get("message", str(a)),
                timestamp=datetime.now().isoformat(),
                details=a
            ))
        for a in collected_data["network_anomalies"]:
            anomalies.append(Anomaly(
                source="network_monitor",
                severity=a.get("severity", "high"),
                message=a.get("message", str(a)),
                timestamp=datetime.now().isoformat(),
                details=a
            ))
        
        # Create report
        report = ClientReport(
            client_name=client["name"],
            client_id=client["id"],
            timestamp=datetime.now().isoformat(),
            health_score=health_score,
            anomalies=anomalies,
            metrics=collected_data["metrics"],
            recommendations=[],
            action_items=[],
            trends={}
        )
        
        # Generate AI recommendations
        print("[INFO] Generating AI recommendations...")
        report.recommendations = self.reporter.generate_recommendations(report)
        
        # Create action items from anomalies
        for anomaly in anomalies:
            if anomaly.severity in ["critical", "high"]:
                report.action_items.append({
                    "priority": anomaly.severity.upper(),
                    "source": anomaly.source,
                    "action": f"Investigate: {anomaly.message[:100]}",
                    "due": "Immediate" if anomaly.severity == "critical" else "24 hours"
                })
        
        return report
    
    def run_all_clients(self) -> List[ClientReport]:
        """Run health check for all configured clients."""
        reports = []
        for client in self.config.get("clients", []):
            report = self.run_health_check(client.get("id"))
            reports.append(report)
        return reports
    
    def display_report(self, report: ClientReport):
        """Display report in console."""
        if RICH_AVAILABLE:
            self._display_rich_report(report)
        else:
            self._display_plain_report(report)
    
    def _display_rich_report(self, report: ClientReport):
        """Display report using rich formatting."""
        console = Console()
        
        # Header
        console.print(Panel.fit(
            f"[bold blue]{report.client_name}[/bold blue] Health Report\n"
            f"Generated: {report.timestamp}",
            title="🏥 Client Health Agent"
        ))
        
        # Health Score
        score_color = "green" if report.health_score.overall >= 80 else "yellow" if report.health_score.overall >= 60 else "red"
        console.print(f"\n[bold]Overall Health Score:[/bold] [{score_color}]{report.health_score.overall}/100[/{score_color}] (Grade: {report.health_score.grade})")
        
        # Component scores table
        table = Table(title="Component Scores")
        table.add_column("Component", style="cyan")
        table.add_column("Score", justify="right")
        table.add_column("Status", justify="center")
        
        components = [
            ("Log Analysis", report.health_score.log_anomalies),
            ("Network Health", report.health_score.network_anomalies),
            ("System Metrics", report.health_score.system_metrics),
            ("Open Tickets", report.health_score.open_tickets)
        ]
        
        for name, score in components:
            status = "✓" if score >= 80 else "⚠" if score >= 60 else "✗"
            table.add_row(name, f"{score:.1f}", status)
        
        console.print(table)
        
        # Metrics
        if report.metrics:
            console.print(f"\n[bold]Current Metrics:[/bold]")
            for key, value in report.metrics.items():
                console.print(f"  {key.upper()}: {value}%")
        
        # Anomalies
        if report.anomalies:
            console.print(f"\n[bold]Anomalies Detected: {len(report.anomalies)}[/bold]")
            for anomaly in report.anomalies[:5]:
                severity_color = "red" if anomaly.severity == "critical" else "yellow" if anomaly.severity == "high" else "white"
                console.print(f"  [{severity_color}]{anomaly.severity.upper()}[/{severity_color}] [{anomaly.source}] {anomaly.message[:80]}")
        
        # Recommendations
        if report.recommendations:
            console.print(f"\n[bold]Recommendations:[/bold]")
            for i, rec in enumerate(report.recommendations, 1):
                console.print(f"  {i}. {rec}")
        
        # Action Items
        if report.action_items:
            console.print(f"\n[bold]Action Items:[/bold]")
            for item in report.action_items:
                priority_color = "red" if item["priority"] == "CRITICAL" else "yellow"
                console.print(f"  [{priority_color}]{item['priority']}[/{priority_color}] {item['action']} (Due: {item['due']})")
    
    def _display_plain_report(self, report: ClientReport):
        """Display report in plain text."""
        print("\n" + "=" * 70)
        print(f"  {report.client_name} Health Report")
        print("=" * 70)
        print(f"Generated: {report.timestamp}")
        print(f"\nOverall Health Score: {report.health_score.overall}/100 (Grade: {report.health_score.grade})")
        
        print("\nComponent Scores:")
        print(f"  Log Analysis:     {report.health_score.log_anomalies:.1f}")
        print(f"  Network Health:   {report.health_score.network_anomalies:.1f}")
        print(f"  System Metrics:   {report.health_score.system_metrics:.1f}")
        print(f"  Open Tickets:     {report.health_score.open_tickets:.1f}")
        
        if report.metrics:
            print("\nCurrent Metrics:")
            for key, value in report.metrics.items():
                print(f"  {key.upper()}: {value}%")
        
        if report.anomalies:
            print(f"\nAnomalies Detected: {len(report.anomalies)}")
            for anomaly in report.anomalies[:5]:
                print(f"  [{anomaly.severity.upper()}] [{anomaly.source}] {anomaly.message[:80]}")
        
        if report.recommendations:
            print("\nRecommendations:")
            for i, rec in enumerate(report.recommendations, 1):
                print(f"  {i}. {rec}")
        
        if report.action_items:
            print("\nAction Items:")
            for item in report.action_items:
                print(f"  [{item['priority']}] {item['action']} (Due: {item['due']})")
        
        print("\n" + "=" * 70)
    
    def save_report(self, report: ClientReport, format: str = "json") -> Path:
        """Save report to file."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"health_report_{report.client_id}_{timestamp}"
        
        if format == "json":
            filepath = self.reports_dir / f"{filename}.json"
            with open(filepath, 'w') as f:
                json.dump(asdict(report), f, indent=2, default=str)
        else:
            filepath = self.reports_dir / f"{filename}.txt"
            with open(filepath, 'w') as f:
                f.write(self._report_to_text(report))
        
        return filepath
    
    def _report_to_text(self, report: ClientReport) -> str:
        """Convert report to plain text."""
        lines = [
            f"Client Health Report: {report.client_name}",
            f"Generated: {report.timestamp}",
            f"",
            f"Overall Health Score: {report.health_score.overall}/100 (Grade: {report.health_score.grade})",
            f"",
            "Component Scores:",
            f"  Log Analysis:     {report.health_score.log_anomalies:.1f}",
            f"  Network Health:   {report.health_score.network_anomalies:.1f}",
            f"  System Metrics:   {report.health_score.system_metrics:.1f}",
            f"  Open Tickets:     {report.health_score.open_tickets:.1f}",
            ""
        ]
        
        if report.metrics:
            lines.append("Current Metrics:")
            for key, value in report.metrics.items():
                lines.append(f"  {key.upper()}: {value}%")
            lines.append("")
        
        if report.anomalies:
            lines.append(f"Anomalies Detected: {len(report.anomalies)}")
            for anomaly in report.anomalies:
                lines.append(f"  [{anomaly.severity.upper()}] [{anomaly.source}] {anomaly.message}")
            lines.append("")
        
        if report.recommendations:
            lines.append("Recommendations:")
            for i, rec in enumerate(report.recommendations, 1):
                lines.append(f"  {i}. {rec}")
            lines.append("")
        
        if report.action_items:
            lines.append("Action Items:")
            for item in report.action_items:
                lines.append(f"  [{item['priority']}] {item['action']} (Due: {item['due']})")
        
        return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description='Client Health Agent - Orchestrates MSP tools and generates health reports'
    )
    parser.add_argument('--client', '-c', help='Client ID to check (default: all clients)')
    parser.add_argument('--config', '-f', default='config.yaml', help='Configuration file')
    parser.add_argument('--output', '-o', choices=['console', 'json', 'both'], default='console',
                       help='Output format')
    parser.add_argument('--schedule', '-s', action='store_true', help='Run scheduled checks')
    parser.add_argument('--all', '-a', action='store_true', help='Check all clients')
    
    args = parser.parse_args()
    
    # Initialize agent
    agent = ClientHealthAgent(config_path=args.config)
    
    # Run health check
    if args.all or args.client:
        report = agent.run_health_check(args.client)
        agent.display_report(report)
        
        if args.output in ['json', 'both']:
            filepath = agent.save_report(report, 'json')
            print(f"\n[INFO] Report saved to: {filepath}")
    elif args.schedule:
        # TODO: Implement scheduled checks
        print("[INFO] Scheduled mode not yet implemented. Use --client or --all.")
    else:
        # Default: run single check
        report = agent.run_health_check()
        agent.display_report(report)
        
        if args.output in ['json', 'both']:
            filepath = agent.save_report(report, 'json')
            print(f"\n[INFO] Report saved to: {filepath}")


if __name__ == '__main__':
    main()