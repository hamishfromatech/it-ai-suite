# 🌐 AI-Powered Network Anomaly Monitor

A local network monitoring tool that uses machine learning (Isolation Forest) to detect unusual network activity and potential security threats. Perfect for MSPs monitoring client networks.

## Features

- 🔍 **Network Scanning** - Scan IP ranges to map network topology
- 🤖 **ML Anomaly Detection** - Identifies unusual port activity, new devices, traffic patterns
- 📊 **Baseline Learning** - Automatically learns "normal" network behavior
- 🚨 **Real-time Alerts** - Slack/Email notifications for anomalies
- 📈 **Visualization** - Network maps and anomaly heatmaps
- 💻 **100% Local** - No data sent to external services

## Quick Start with UV (Recommended)

### Install UV
```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Setup (Requires Nmap)
```bash
# Install nmap first:
# - Windows: https://nmap.org/download.html
# - Linux: sudo apt-get install nmap  
# - macOS: brew install nmap

# Clone repository
git clone https://github.com/it-companies/ai-suite
cd ai-suite/04-network-anomaly-monitor

# Run with UV (auto-installs python-nmap, scikit-learn, pandas)
uv run network_monitor.py --target 192.168.1.0/24 --baseline
```

### Install as Package
```bash
uv pip install -e .

# Run via entry point
network-monitor --target 192.168.1.0/24 --baseline
# or shortcut
nm --monitor --interval 300
```

## Requirements

```bash
# With UV (auto-installed)
uv run network_monitor.py --help

# Traditional install
pip install -r requirements.txt
```

**Note**: `python-nmap` requires Nmap to be installed on your system:
- **Windows**: Download from https://nmap.org/download.html
- **Linux**: `sudo apt-get install nmap`
- **macOS**: `brew install nmap`

## Usage

### With UV (Recommended)

```bash
# Initial baseline scan
uv run network_monitor.py --target 192.168.1.0/24 --baseline

# Continuous monitoring with alerts
uv run network_monitor.py --monitor --target 192.168.1.0/24 --interval 300

# Single scan with anomaly detection
uv run network_monitor.py --target 192.168.1.0/24 --check-anomalies
```

### Traditional

```bash
# Initial Scan (Baseline)
python network_monitor.py --baseline --target 192.168.1.0/24

# Monitor Mode
python network_monitor.py --monitor --target 192.168.1.0/24 --interval 300

# Single Scan with Anomaly Detection
python network_monitor.py --target 192.168.1.0/24 --check-anomalies
```

## How It Works

1. **Network Scan** - Uses nmap to scan target range, gather port states
2. **Feature Extraction** - Creates fingerprints of each host:
   - Open port counts
   - Port patterns (web, mail, database, etc.)
   - Service types
   - Historical behavior
3. **Baseline Training** - Multiple scans establish "normal" patterns
4. **Anomaly Detection** - Isolation Forest identifies outliers:
   - New devices appearing
   - Unusual port combinations
   - Devices going offline unexpectedly
5. **Alerting** - Sends notifications for detected anomalies

## What It Detects

- 🔴 **Rogue Devices** - New hosts appearing on network
- 🔴 **Open Ports** - Unexpected open ports (security risk)
- 🔴 **Missing Devices** - Expected devices offline
- 🔴 **Service Changes** - Old services stopped, new services started
- 🟡 **Pattern Anomalies** - Unusual port combinations

## Example Output

```
[BASELINE] Creating initial network baseline...
[INFO] Scanning 192.168.1.0/24...
[INFO] Found 23 hosts
[INFO] Baseline saved: ./baseline_20240115.json

[MONITOR] Checking for anomalies...
[INFO] Scanning 192.168.1.0/24...
[ALERT] ANOMALY DETECTED: New host 192.168.1.47
  - Score: -0.87 (High anomaly)
  - Open ports: 22, 3389, 5985
  - Services: SSH, RDP, WinRM
  - Action: Review for unauthorized access
```

## Configuration

Edit `config.yaml`:

```yaml
# Scan settings
scan:
  ports: "22,80,443,3389,5900,5985"  # Common ports to check
  timeout: 300  # Seconds per host
  threads: 100  # Parallel scans

# Anomaly detection
anomaly_detection:
  contamination: 0.05  # Expected % of anomalies
  min_score_threshold: -0.5  # Alert threshold

# Alerting
alerts:
  slack:
    webhook_url: ""  # Your Slack webhook
    enabled: false
  email:
    smtp_server: "smtp.gmail.com"
    enabled: false

# Monitoring settings
monitoring:
  check_interval: 300  # Seconds between scans
  max_history: 100     # Number of scans to keep
```

## MSP Use Cases

- **Client Network Monitoring** - 24/7 monitoring of client networks
- **Security Auditing** - Detect unauthorized devices and ports
- **Change Detection** - Track network changes over time
- **Compliance** - Document network state for audits
- **Incident Response** - Quick identification of suspicious activity

## Network Fingerprint Features

Each host is represented by features like:
- `total_open_ports` - Count of open ports
- `web_ports` - HTTP/HTTPS (80, 443)
- `remote_access` - RDP, SSH, VNC (3389, 22, 5900)
- `database_ports` - MySQL, PostgreSQL, MS SQL (3306, 5432, 1433)
- `mail_ports` - SMTP, IMAP, POP3 (25, 143, 110)
- `uptime_indicator` - How long host has been up
- `previous_appearances` - How often seen in past scans

## Performance Notes

- **Scan Time**: ~2-5 minutes for /24 network
- **Baseline**: Needs 3-5 scans for accurate normal behavior
- **CPU Usage**: Low (uses Isolation Forest from scikit-learn)
- **Memory**: ~100MB for 1000 host network
- **Disk**: ~1MB per scan stored

## Security Considerations

⚠️ **Warning**: This tool performs active network scanning
- Only scan networks you own or have permission to scan
- Some networks may have IDS/IPS that flag scans
- Consider scanning during off-peak hours
- Always obtain written authorization for client networks
