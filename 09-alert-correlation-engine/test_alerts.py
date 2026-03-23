#!/usr/bin/env python3
from alert_correlation import AlertCorrelationEngine, Alert
from datetime import datetime

# Create test alerts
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

# Initialize engine
engine = AlertCorrelationEngine()

# Process alerts
result = engine.process_alerts(alerts)

# Display results
engine.display_results(result)