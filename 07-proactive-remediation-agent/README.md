# 🔧 Proactive Remediation Agent

An AI-powered agent that detects common IT issues and attempts automatic remediation. Supports human-in-the-loop approval for critical changes.

## Features

- 🔍 **Issue Detection** - Monitors CPU, memory, disk, services, and more
- 🤖 **AI Analysis** - Uses local LLM to analyze issues and suggest fixes
- ⚡ **Auto-Remediation** - Executes safe fixes automatically
- 👤 **Human-in-the-Loop** - Requires approval for critical actions
- 📝 **Audit Logging** - Complete history of all actions taken
- 🔄 **Rollback Support** - Can undo changes if remediation fails
- 🛡️ **Safety First** - Blacklist dangerous commands, rate limits

## Quick Start with UV

```bash
# Navigate to the agent
cd 07-proactive-remediation-agent

# Scan for issues (no changes)
uv run proactive_remediation.py --scan

# Scan and show remediation plan (dry run)
uv run proactive_remediation.py --dry-run

# Interactive mode (approve each action)
uv run proactive_remediation.py --interactive

# Automatic remediation
uv run proactive_remediation.py --remediate

# Run as daemon (continuous monitoring)
uv run proactive_remediation.py --daemon
```

## Prerequisites

1. Install Ollama: https://ollama.com
2. Pull a model: `ollama pull gemma3`
3. Configure issues in `config.yaml`

## Detected Issues

| Issue | Severity | Auto-Fix |
|-------|----------|----------|
| High CPU Usage | High | Identify/kill processes |
| High Memory Usage | High | Clear cache, restart services |
| Disk Space Critical | Critical | Clear temp/logs |
| Service Down | Critical | Restart service |
| Certificate Expiring | Warning | Renew certificate |
| Port Blocked | Warning | Open firewall port |

## Configuration

Edit `config.yaml` to customize:

```yaml
# Detection thresholds
detection:
  thresholds:
    cpu_high: 90
    memory_high: 90
    disk_critical: 95
    disk_warning: 85

# Remediation settings
remediation:
  auto_remediate: true
  human_in_the_loop: true
  max_attempts: 3
  cooldown: 60

# Safety settings
safety:
  blacklist:
    - "rm -rf /"
    - "dd if="
    - "mkfs"
  critical_services:
    - "sshd"
    - "systemd"
```

## Usage Examples

### Scan Only

```bash
uv run proactive_remediation.py --scan
```

Output:
```
[INFO] Scanning for issues...
[INFO] Found 2 issue(s)

High CPU Usage
  Severity: high
  Description: CPU usage at 94.2% (threshold: 90%)
  
  Top Processes:
    - java (PID 1234): 45%
    - python (PID 5678): 32%

Disk Space Critical
  Severity: critical
  Description: Disk / at 97.5% (critical threshold: 95%)
```

### Interactive Mode

```bash
uv run proactive_remediation.py --interactive
```

Output:
```
Issue: High CPU Usage
Severity: high
Description: CPU usage at 94.2%

AI Analysis:
  Root Cause: Runaway Java process consuming excessive CPU
  Immediate Actions:
    - Identify top CPU-consuming processes
    - Kill or restart runaway process

Action: identify_process
  Script: ps aux --sort=-%cpu | head -10
  Safe: True, Requires Approval: False
  ✓ Success

Action: kill_runaway
  Script: pkill -9 java
  Safe: False, Requires Approval: True
Execute this action? (y/n): y
  ✓ Success
```

### Daemon Mode

```bash
uv run proactive_remediation.py --daemon
```

Runs continuously, checking every 5 minutes (configurable).

## Safety Features

### Blacklist

Commands that are never executed:

```yaml
safety:
  blacklist:
    - "rm -rf /"
    - "dd if="
    - "mkfs"
    - "fdisk"
    - "shutdown"
    - "reboot"
```

### Approval Required

Critical actions require human approval:

```yaml
remediation:
  human_in_the_loop: true
```

### Rate Limiting

```yaml
remediation:
  max_attempts: 3
  cooldown: 60  # seconds between attempts
```

## Audit Log

All actions are logged to `remediation_audit.log`:

```json
{
  "timestamp": "2024-01-15T06:00:00",
  "issue_id": "cpu_high_20240115060000",
  "action": "kill_runaway",
  "script": "pkill -9 java",
  "status": "success",
  "output": "",
  "user": "system",
  "rollback_available": false
}
```

## Custom Remediation Scripts

Add custom remediation in `config.yaml`:

```yaml
issues:
  custom_issue:
    name: "Custom Application Error"
    severity: "warning"
    detection:
      type: "log_pattern"
      pattern: "ERROR.*custom_app"
    remediation:
      - name: "restart_app"
        script: "systemctl restart custom_app"
        safe: true
      - name: "clear_cache"
        script: "rm -rf /var/cache/custom_app/*"
        safe: true
```

## AI-Powered Analysis

When AI is enabled, the agent:

1. Analyzes issue context
2. Identifies root cause
3. Suggests remediation steps
4. Assesses risk level
5. Recommends prevention measures

Example AI output:
```
AI Analysis:
  Root Cause: Java heap memory leak causing GC pressure
  Immediate Actions:
    - Restart Java application
    - Increase heap size
    - Enable GC logging
  Prevention:
    - Monitor heap usage trends
    - Set up memory alerts
    - Schedule regular restarts
  Risks:
    restart_application: medium
```

## MSP Use Cases

- **Proactive Monitoring** - Fix issues before users notice
- **After-Hours Support** - Auto-remediate common issues overnight
- **Reduced Ticket Volume** - Prevent issues from becoming tickets
- **Consistent Remediation** - Standardized fix procedures
- **Audit Trail** - Complete history for compliance

## Integration

Use as a Python module:

```python
from proactive_remediation import ProactiveRemediationAgent

agent = ProactiveRemediationAgent()
issues = agent.scan()
results = agent.remediate(issues, dry_run=True)
```

## Troubleshooting

**Issue**: "psutil not available"
- Install: `pip install psutil`

**Issue**: "Permission denied" when running scripts
- Run with appropriate privileges
- Check user has required permissions

**Issue**: "Ollama not available"
- Run: `ollama serve`
- Pull model: `ollama pull gemma3`

## Best Practices

1. **Start with dry-run mode** to see what would happen
2. **Use interactive mode** for critical systems
3. **Review audit logs** regularly
4. **Customize thresholds** for your environment
5. **Test remediation scripts** in staging first