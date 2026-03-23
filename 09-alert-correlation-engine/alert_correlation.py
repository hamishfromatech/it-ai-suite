#!/usr/bin/env python3
"""
Alert Correlation Engine - Reduces alert fatigue by correlating and prioritizing alerts.

Groups related alerts, calculates business impact, and suggests root causes.
"""

import argparse
import hashlib
import json
import os
import re
import sys
from collections import defaultdict
from dataclasses import dataclass, field, asdict
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional, Any, Set, Tuple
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
    import numpy as np
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    ML_AVAILABLE = True
except ImportError:
    ML_AVAILABLE = False

try:
    import ollama
    OLLAMA_AVAILABLE = True
except ImportError:
    OLLAMA_AVAILABLE = False


@dataclass
class Alert:
    """Represents a single alert."""
    id: str
    timestamp: str
    source: str
    system: str
    alert_type: str
    severity: str
    message: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    client: str = "default"
    environment: str = "production"
    dedup_key: str = ""
    correlation_id: str = ""


@dataclass
class Incident:
    """Represents a correlated group of alerts."""
    id: str
    alerts: List[Alert]
    start_time: str
    last_update: str
    root_cause: str
    impact_score: float
    priority: str
    status: str = "open"
    suggested_actions: List[str] = field(default_factory=list)
    affected_systems: List[str] = field(default_factory=list)


@dataclass
class CorrelationResult:
    """Result of alert correlation."""
    incidents: List[Incident]
    suppressed_count: int
    total_alerts: int
    unique_alerts: int
    processing_time: float


class AlertDeduplicator:
    """Deduplicates similar alerts."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.dedup_config = config.get("deduplication", {})
        self.enabled = self.dedup_config.get("enabled", True)
        self.window = self.dedup_config.get("window", 300)
        self.fields = self.dedup_config.get("fields", ["source", "system", "alert_type"])
        self.fuzzy_threshold = self.dedup_config.get("fuzzy_threshold", 0.9)
        self.seen_alerts: Dict[str, Tuple[Alert, datetime]] = {}
    
    def deduplicate(self, alerts: List[Alert]) -> Tuple[List[Alert], int]:
        """Remove duplicate alerts."""
        if not self.enabled:
            return alerts, 0
        
        unique_alerts = []
        suppressed = 0
        
        for alert in alerts:
            dedup_key = self._generate_dedup_key(alert)
            alert.dedup_key = dedup_key
            
            # Check if we've seen this alert recently
            if dedup_key in self.seen_alerts:
                seen_alert, seen_time = self.seen_alerts[dedup_key]
                alert_time = datetime.fromisoformat(alert.timestamp)
                
                if (alert_time - seen_time).total_seconds() < self.window:
                    # Duplicate within window
                    suppressed += 1
                    continue
            
            # New unique alert
            unique_alerts.append(alert)
            self.seen_alerts[dedup_key] = (alert, datetime.fromisoformat(alert.timestamp))
        
        # Clean old entries
        self._cleanup_old_entries()
        
        return unique_alerts, suppressed
    
    def _generate_dedup_key(self, alert: Alert) -> str:
        """Generate deduplication key for an alert."""
        key_parts = []
        for field in self.fields:
            value = getattr(alert, field, "")
            if value:
                key_parts.append(str(value))
        
        # Add normalized message
        normalized_msg = self._normalize_message(alert.message)
        key_parts.append(normalized_msg[:50])  # Use first 50 chars
        
        key_string = "|".join(key_parts)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _normalize_message(self, message: str) -> str:
        """Normalize message for comparison."""
        # Remove timestamps
        message = re.sub(r'\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}', '', message)
        # Remove IP addresses
        message = re.sub(r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}', 'IP', message)
        # Remove numbers
        message = re.sub(r'\d+', 'N', message)
        # Lowercase
        message = message.lower()
        return message.strip()
    
    def _cleanup_old_entries(self):
        """Remove old entries from seen alerts."""
        cutoff = datetime.now() - timedelta(seconds=self.window * 2)
        self.seen_alerts = {
            k: v for k, v in self.seen_alerts.items()
            if v[1] > cutoff
        }


class AlertCorrelator:
    """Correlates related alerts into incidents."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.correlation_config = config.get("correlation", {})
        self.time_window = self.correlation_config.get("time_window", 300)
        self.similarity_threshold = self.correlation_config.get("similarity_threshold", 0.7)
        self.strategies = self.correlation_config.get("strategies", {})
        
        self.vectorizer = None
        if ML_AVAILABLE:
            self.vectorizer = TfidfVectorizer(max_features=100)
    
    def correlate(self, alerts: List[Alert]) -> List[Incident]:
        """Correlate alerts into incidents."""
        if not alerts:
            return []
        
        # Group alerts by time window
        time_groups = self._group_by_time(alerts)
        
        # Correlate within each time group
        incidents = []
        for time_group in time_groups:
            # Find related alerts
            clusters = self._cluster_alerts(time_group)
            
            # Create incidents from clusters
            for cluster in clusters:
                incident = self._create_incident(cluster)
                incidents.append(incident)
        
        return incidents
    
    def _group_by_time(self, alerts: List[Alert]) -> List[List[Alert]]:
        """Group alerts by time window."""
        if not alerts:
            return []
        
        # Sort by timestamp
        sorted_alerts = sorted(alerts, key=lambda a: a.timestamp)
        
        groups = []
        current_group = [sorted_alerts[0]]
        group_start = datetime.fromisoformat(sorted_alerts[0].timestamp)
        
        for alert in sorted_alerts[1:]:
            alert_time = datetime.fromisoformat(alert.timestamp)
            
            if (alert_time - group_start).total_seconds() <= self.time_window:
                current_group.append(alert)
            else:
                groups.append(current_group)
                current_group = [alert]
                group_start = alert_time
        
        groups.append(current_group)
        return groups
    
    def _cluster_alerts(self, alerts: List[Alert]) -> List[List[Alert]]:
        """Cluster related alerts."""
        if len(alerts) == 1:
            return [alerts]
        
        # Build similarity matrix
        n = len(alerts)
        similarity_matrix = np.zeros((n, n)) if ML_AVAILABLE else [[0] * n for _ in range(n)]
        
        for i in range(n):
            for j in range(i + 1, n):
                similarity = self._calculate_similarity(alerts[i], alerts[j])
                if ML_AVAILABLE:
                    similarity_matrix[i, j] = similarity
                    similarity_matrix[j, i] = similarity
                else:
                    similarity_matrix[i][j] = similarity
                    similarity_matrix[j][i] = similarity
        
        # Cluster using similarity threshold
        clusters = []
        assigned = set()
        
        for i in range(n):
            if i in assigned:
                continue
            
            cluster = [alerts[i]]
            assigned.add(i)
            
            for j in range(i + 1, n):
                if j in assigned:
                    continue
                
                sim = similarity_matrix[i][j] if ML_AVAILABLE else similarity_matrix[i][j]
                if sim >= self.similarity_threshold:
                    cluster.append(alerts[j])
                    assigned.add(j)
            
            clusters.append(cluster)
        
        return clusters
    
    def _calculate_similarity(self, alert1: Alert, alert2: Alert) -> float:
        """Calculate similarity between two alerts."""
        score = 0.0
        total_weight = 0.0
        
        # Same source
        if self.strategies.get("same_source", {}).get("enabled", True):
            weight = self.strategies.get("same_source", {}).get("weight", 0.3)
            if alert1.source == alert2.source:
                score += weight
            total_weight += weight
        
        # Same system
        if self.strategies.get("same_system", {}).get("enabled", True):
            weight = self.strategies.get("same_system", {}).get("weight", 0.4)
            if alert1.system == alert2.system:
                score += weight
            total_weight += weight
        
        # Similar content
        if self.strategies.get("similar_content", {}).get("enabled", True):
            weight = self.strategies.get("similar_content", {}).get("weight", 0.3)
            content_sim = self._content_similarity(alert1.message, alert2.message)
            score += weight * content_sim
            total_weight += weight
        
        # Causal relationship
        if self.strategies.get("causal", {}).get("enabled", True):
            weight = self.strategies.get("causal", {}).get("weight", 0.5)
            if self._is_causal(alert1, alert2):
                score += weight
            total_weight += weight
        
        return score / total_weight if total_weight > 0 else 0.0
    
    def _content_similarity(self, text1: str, text2: str) -> float:
        """Calculate content similarity using TF-IDF."""
        if not ML_AVAILABLE or not self.vectorizer:
            # Fallback to simple comparison
            words1 = set(text1.lower().split())
            words2 = set(text2.lower().split())
            if not words1 or not words2:
                return 0.0
            intersection = len(words1 & words2)
            union = len(words1 | words2)
            return intersection / union if union > 0 else 0.0
        
        try:
            tfidf = self.vectorizer.fit_transform([text1, text2])
            similarity = cosine_similarity(tfidf[0:1], tfidf[1:2])
            return float(similarity[0][0])
        except:
            return 0.0
    
    def _is_causal(self, alert1: Alert, alert2: Alert) -> bool:
        """Check if alert1 could cause alert2."""
        # Known causal patterns
        causal_patterns = [
            (["outage", "down", "unavailable"], ["timeout", "connection_refused", "error"]),
            (["high_cpu", "high_memory", "disk_full"], ["slow", "timeout", "degraded"]),
            (["network_issue", "packet_loss"], ["timeout", "connection_error"]),
        ]
        
        for causes, effects in causal_patterns:
            if any(c in alert1.alert_type.lower() for c in causes):
                if any(e in alert2.alert_type.lower() for e in effects):
                    return True
        
        return False
    
    def _create_incident(self, alerts: List[Alert]) -> Incident:
        """Create an incident from a cluster of alerts."""
        # Generate incident ID
        incident_id = hashlib.md5(
            "|".join(a.id for a in alerts).encode()
        ).hexdigest()[:8]
        
        # Get time range
        timestamps = [datetime.fromisoformat(a.timestamp) for a in alerts]
        start_time = min(timestamps).isoformat()
        last_update = max(timestamps).isoformat()
        
        # Get affected systems
        affected_systems = list(set(a.system for a in alerts))
        
        # Determine root cause (most severe or first alert)
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
        root_alert = min(alerts, key=lambda a: severity_order.get(a.severity.lower(), 5))
        
        return Incident(
            id=incident_id,
            alerts=alerts,
            start_time=start_time,
            last_update=last_update,
            root_cause=root_alert.message,
            impact_score=0.0,  # Will be calculated later
            priority="medium",  # Will be determined later
            affected_systems=affected_systems
        )


class ImpactCalculator:
    """Calculates business impact of incidents."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.impact_config = config.get("impact", {})
        self.system_weights = self.impact_config.get("system_weights", {})
        self.alert_weights = self.impact_config.get("alert_weights", {})
        self.client_weights = self.impact_config.get("client_weights", {})
    
    def calculate_impact(self, incident: Incident) -> float:
        """Calculate business impact score for an incident."""
        score = 0.0
        
        # Alert severity contribution
        severity_scores = {"critical": 30, "high": 20, "medium": 10, "low": 5, "info": 1}
        for alert in incident.alerts:
            score += severity_scores.get(alert.severity.lower(), 5)
        
        # System criticality
        for system in incident.affected_systems:
            env = "production"  # Default
            for alert in incident.alerts:
                if alert.environment:
                    env = alert.environment
                    break
            score += self.system_weights.get(env, 1)
        
        # Alert type contribution
        for alert in incident.alerts:
            score += self.alert_weights.get(alert.alert_type.lower(), 1)
        
        # Client priority
        for alert in incident.alerts:
            score += self.client_weights.get(alert.client.lower(), 1)
        
        # Time factor (business hours)
        if self._is_business_hours():
            score *= 1.5
        
        # Normalize to 0-100
        return min(100, score)
    
    def _is_business_hours(self) -> bool:
        """Check if current time is within business hours."""
        business_hours = self.impact_config.get("business_hours", {})
        start = business_hours.get("start", "09:00")
        end = business_hours.get("end", "18:00")
        
        now = datetime.now()
        start_time = datetime.strptime(start, "%H:%M").replace(
            year=now.year, month=now.month, day=now.day
        )
        end_time = datetime.strptime(end, "%H:%M").replace(
            year=now.year, month=now.month, day=now.day
        )
        
        return start_time <= now <= end_time


class PriorityAssigner:
    """Assigns priority to incidents."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.levels = config.get("prioritization", {}).get("levels", {})
    
    def assign_priority(self, incident: Incident) -> str:
        """Assign priority based on impact score."""
        for level_name, level_config in self.levels.items():
            min_score = level_config.get("min_score", 0)
            if incident.impact_score >= min_score:
                return level_name
        
        return "info"
    
    def get_response_time(self, priority: str) -> int:
        """Get expected response time in minutes."""
        level_config = self.levels.get(priority, {})
        return level_config.get("response_time", 1440)
    
    def should_escalate(self, priority: str) -> bool:
        """Check if priority requires escalation."""
        level_config = self.levels.get(priority, {})
        return level_config.get("escalation", False)


class RootCauseAnalyzer:
    """Analyzes root cause using AI."""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.rc_config = config.get("root_cause", {})
        self.enabled = self.rc_config.get("enabled", True)
        self.use_ai = self.rc_config.get("use_ai", True) and OLLAMA_AVAILABLE
        self.patterns = self.rc_config.get("patterns", [])
        self.model = config.get("ai", {}).get("model", "gemma3")
        self.temperature = config.get("ai", {}).get("temperature", 0.2)
    
    def analyze(self, incident: Incident) -> Tuple[str, List[str]]:
        """Analyze root cause and suggest actions."""
        if self.use_ai:
            return self._ai_analysis(incident)
        else:
            return self._pattern_analysis(incident)
    
    def _ai_analysis(self, incident: Incident) -> Tuple[str, List[str]]:
        """Use AI to analyze root cause."""
        # Prepare context
        alerts_summary = []
        for alert in incident.alerts[:10]:
            alerts_summary.append({
                "source": alert.source,
                "system": alert.system,
                "type": alert.alert_type,
                "severity": alert.severity,
                "message": alert.message[:100]
            })
        
        prompt = f"""Analyze this incident and determine the root cause and suggested actions.

Incident ID: {incident.id}
Start Time: {incident.start_time}
Affected Systems: {', '.join(incident.affected_systems)}
Number of Alerts: {len(incident.alerts)}

Alerts:
{json.dumps(alerts_summary, indent=2)}

Provide:
1. Root cause analysis (1-2 sentences)
2. 3-5 suggested actions (prioritized)

Respond in JSON format:
{{
    "root_cause": "...",
    "suggested_actions": ["action1", "action2", ...]
}}"""

        try:
            response = ollama.chat(
                model=self.model,
                messages=[
                    {'role': 'system', 'content': 'You are an IT operations expert analyzing incidents.'},
                    {'role': 'user', 'content': prompt}
                ],
                options={'temperature': self.temperature}
            )
            
            content = response['message']['content']
            
            # Try to parse JSON
            try:
                json_match = re.search(r'\{.*\}', content, re.DOTALL)
                if json_match:
                    result = json.loads(json_match.group())
                    return result.get("root_cause", incident.root_cause), result.get("suggested_actions", [])
            except:
                pass
            
            # Fallback to pattern analysis
            return self._pattern_analysis(incident)
            
        except Exception as e:
            return self._pattern_analysis(incident)
    
    def _pattern_analysis(self, incident: Incident) -> Tuple[str, List[str]]:
        """Analyze using known patterns."""
        # Check for known patterns
        for pattern in self.patterns:
            if self._matches_pattern(incident, pattern):
                return pattern["description"], self._get_pattern_actions(pattern)
        
        # Default analysis
        root_cause = incident.root_cause
        suggested_actions = [
            f"Investigate {incident.affected_systems[0]}",
            "Check recent changes",
            "Review logs for errors",
            "Verify network connectivity"
        ]
        
        return root_cause, suggested_actions
    
    def _matches_pattern(self, incident: Incident, pattern: Dict) -> bool:
        """Check if incident matches a known pattern."""
        indicators = pattern.get("indicators", [])
        
        for indicator in indicators:
            if indicator == "multiple_alerts_same_time":
                if len(incident.alerts) > 3:
                    return True
            elif indicator == "dependency_chain":
                if len(incident.affected_systems) > 2:
                    return True
            elif indicator in ["timeout_errors", "connection_refused"]:
                for alert in incident.alerts:
                    if indicator.replace("_", " ") in alert.message.lower():
                        return True
        
        return False
    
    def _get_pattern_actions(self, pattern: Dict) -> List[str]:
        """Get suggested actions for a pattern."""
        pattern_actions = {
            "cascade_failure": [
                "Identify the initial failing system",
                "Check for cascading dependencies",
                "Isolate affected systems",
                "Restore services in reverse order of failure"
            ],
            "network_issue": [
                "Check network device status",
                "Verify DNS resolution",
                "Test connectivity between systems",
                "Review firewall rules"
            ],
            "resource_exhaustion": [
                "Identify resource-intensive processes",
                "Scale up resources if needed",
                "Implement resource limits",
                "Schedule resource-intensive tasks"
            ]
        }
        
        return pattern_actions.get(pattern["name"], [
            "Investigate affected systems",
            "Check recent changes",
            "Review logs for errors"
        ])


class AlertCorrelationEngine:
    """Main orchestrator for alert correlation."""
    
    def __init__(self, config_path: str = "config.yaml"):
        self.config_path = Path(config_path)
        self.config = self._load_config()
        
        self.deduplicator = AlertDeduplicator(self.config)
        self.correlator = AlertCorrelator(self.config)
        self.impact_calculator = ImpactCalculator(self.config)
        self.priority_assigner = PriorityAssigner(self.config)
        self.root_cause_analyzer = RootCauseAnalyzer(self.config)
        
        self.console = Console() if RICH_AVAILABLE else None
    
    def _load_config(self) -> Dict:
        """Load configuration."""
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        return {"correlation": {}, "impact": {}, "prioritization": {}, "root_cause": {}}
    
    def process_alerts(self, alerts: List[Alert]) -> CorrelationResult:
        """Process alerts through the correlation pipeline."""
        start_time = datetime.now()
        
        if self.console:
            self.console.print(f"[bold blue]Processing {len(alerts)} alerts...[/bold blue]")
        else:
            print(f"[INFO] Processing {len(alerts)} alerts...")
        
        # Step 1: Deduplicate
        if self.console:
            self.console.print("  [dim]Deduplicating alerts...[/dim]")
        unique_alerts, suppressed = self.deduplicator.deduplicate(alerts)
        
        # Step 2: Correlate
        if self.console:
            self.console.print("  [dim]Correlating related alerts...[/dim]")
        incidents = self.correlator.correlate(unique_alerts)
        
        # Step 3: Calculate impact and assign priority
        if self.console:
            self.console.print("  [dim]Calculating impact and priority...[/dim]")
        for incident in incidents:
            incident.impact_score = self.impact_calculator.calculate_impact(incident)
            incident.priority = self.priority_assigner.assign_priority(incident)
        
        # Step 4: Root cause analysis
        if self.console:
            self.console.print("  [dim]Analyzing root causes...[/dim]")
        for incident in incidents:
            root_cause, actions = self.root_cause_analyzer.analyze(incident)
            incident.root_cause = root_cause
            incident.suggested_actions = actions
        
        processing_time = (datetime.now() - start_time).total_seconds()
        
        return CorrelationResult(
            incidents=incidents,
            suppressed_count=suppressed,
            total_alerts=len(alerts),
            unique_alerts=len(unique_alerts),
            processing_time=processing_time
        )
    
    def load_alerts_from_file(self, filepath: str) -> List[Alert]:
        """Load alerts from a JSON file."""
        alerts = []
        
        with open(filepath, 'r') as f:
            data = json.load(f)
        
        # Handle both single alert and list of alerts
        if isinstance(data, dict):
            data = [data]
        
        for item in data:
            alert = Alert(
                id=item.get("id", hashlib.md5(str(item).encode()).hexdigest()[:8]),
                timestamp=item.get("timestamp", datetime.now().isoformat()),
                source=item.get("source", "unknown"),
                system=item.get("system", item.get("host", "unknown")),
                alert_type=item.get("alert_type", item.get("type", "unknown")),
                severity=item.get("severity", "medium"),
                message=item.get("message", item.get("msg", "")),
                metadata=item.get("metadata", {}),
                client=item.get("client", "default"),
                environment=item.get("environment", "production")
            )
            alerts.append(alert)
        
        return alerts
    
    def display_results(self, result: CorrelationResult):
        """Display correlation results."""
        if self.console:
            self._display_rich_results(result)
        else:
            self._display_plain_results(result)
    
    def _display_rich_results(self, result: CorrelationResult):
        """Display results with rich formatting."""
        self.console.print(Panel.fit(
            f"[bold]Alert Correlation Results[/bold]\n"
            f"Total Alerts: {result.total_alerts}\n"
            f"Unique Alerts: {result.unique_alerts}\n"
            f"Suppressed: {result.suppressed_count}\n"
            f"Incidents: {len(result.incidents)}\n"
            f"Processing Time: {result.processing_time:.2f}s",
            title=":bell: Alert Correlation Engine"
        ))
        
        # Incidents table
        for incident in result.incidents:
            priority_color = {
                "critical": "red",
                "high": "yellow",
                "medium": "blue",
                "low": "green",
                "info": "white"
            }.get(incident.priority, "white")
            
            self.console.print(f"\n[bold]Incident {incident.id}[/bold]")
            self.console.print(f"  Priority: [{priority_color}]{incident.priority.upper()}[/{priority_color}]")
            self.console.print(f"  Impact Score: {incident.impact_score:.1f}")
            self.console.print(f"  Alerts: {len(incident.alerts)}")
            self.console.print(f"  Systems: {', '.join(incident.affected_systems)}")
            self.console.print(f"  Root Cause: {incident.root_cause}")
            
            if incident.suggested_actions:
                self.console.print("  [bold]Suggested Actions:[/bold]")
                for i, action in enumerate(incident.suggested_actions[:5], 1):
                    self.console.print(f"    {i}. {action}")
    
    def _display_plain_results(self, result: CorrelationResult):
        """Display results in plain text."""
        print("\n" + "="*60)
        print("Alert Correlation Results")
        print("="*60)
        print(f"Total Alerts: {result.total_alerts}")
        print(f"Unique Alerts: {result.unique_alerts}")
        print(f"Suppressed: {result.suppressed_count}")
        print(f"Incidents: {len(result.incidents)}")
        print(f"Processing Time: {result.processing_time:.2f}s")
        
        for incident in result.incidents:
            print(f"\n{'='*40}")
            print(f"Incident {incident.id}")
            print(f"  Priority: {incident.priority.upper()}")
            print(f"  Impact Score: {incident.impact_score:.1f}")
            print(f"  Alerts: {len(incident.alerts)}")
            print(f"  Systems: {', '.join(incident.affected_systems)}")
            print(f"  Root Cause: {incident.root_cause}")
            
            if incident.suggested_actions:
                print("  Suggested Actions:")
                for i, action in enumerate(incident.suggested_actions[:5], 1):
                    print(f"    {i}. {action}")
    
    def save_results(self, result: CorrelationResult, output_path: str):
        """Save results to file."""
        output = {
            "timestamp": datetime.now().isoformat(),
            "summary": {
                "total_alerts": result.total_alerts,
                "unique_alerts": result.unique_alerts,
                "suppressed": result.suppressed_count,
                "incidents": len(result.incidents),
                "processing_time": result.processing_time
            },
            "incidents": [
                {
                    "id": inc.id,
                    "priority": inc.priority,
                    "impact_score": inc.impact_score,
                    "start_time": inc.start_time,
                    "last_update": inc.last_update,
                    "root_cause": inc.root_cause,
                    "affected_systems": inc.affected_systems,
                    "suggested_actions": inc.suggested_actions,
                    "alerts": [
                        {
                            "id": a.id,
                            "source": a.source,
                            "system": a.system,
                            "severity": a.severity,
                            "message": a.message
                        } for a in inc.alerts
                    ]
                } for inc in result.incidents
            ]
        }
        
        with open(output_path, 'w') as f:
            json.dump(output, f, indent=2)
        
        if self.console:
            self.console.print(f"[green]Results saved to: {output_path}[/green]")
        else:
            print(f"[INFO] Results saved to: {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description='Alert Correlation Engine - Correlate and prioritize alerts'
    )
    parser.add_argument('--input', '-i', required=True, help='Input file with alerts (JSON)')
    parser.add_argument('--output', '-o', help='Output file for results (JSON)')
    parser.add_argument('--config', '-c', default='config.yaml', help='Configuration file')
    parser.add_argument('--demo', '-d', action='store_true', help='Run with demo data')
    
    args = parser.parse_args()
    
    # Initialize engine
    engine = AlertCorrelationEngine(config_path=args.config)
    
    # Load alerts
    if args.demo:
        # Generate demo alerts
        alerts = [
            Alert(
                id="alert-001",
                timestamp=datetime.now().isoformat(),
                source="monitoring-server-1",
                system="web-server-1",
                alert_type="outage",
                severity="critical",
                message="Web server not responding",
                client="acme",
                environment="production"
            ),
            Alert(
                id="alert-002",
                timestamp=datetime.now().isoformat(),
                source="monitoring-server-1",
                system="web-server-1",
                alert_type="timeout",
                severity="high",
                message="Connection timeout to web server",
                client="acme",
                environment="production"
            ),
            Alert(
                id="alert-003",
                timestamp=datetime.now().isoformat(),
                source="monitoring-server-1",
                system="db-server-1",
                alert_type="high_cpu",
                severity="medium",
                message="Database CPU usage at 95%",
                client="acme",
                environment="production"
            ),
            Alert(
                id="alert-004",
                timestamp=datetime.now().isoformat(),
                source="monitoring-server-2",
                system="app-server-1",
                alert_type="degradation",
                severity="medium",
                message="Application response time degraded",
                client="globex",
                environment="staging"
            ),
        ]
    else:
        alerts = engine.load_alerts_from_file(args.input)
    
    # Process alerts
    result = engine.process_alerts(alerts)
    
    # Display results
    engine.display_results(result)
    
    # Save results
    if args.output:
        engine.save_results(result, args.output)


if __name__ == '__main__':
    main()
