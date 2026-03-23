# 📋 Client Onboarding Scanner

Automated discovery and documentation for new MSP client onboarding. Scans networks, inventories assets, assesses security posture, and generates comprehensive documentation.

## Features

- 🔍 **Network Discovery** - Automatic device and service detection
- 📊 **Asset Inventory** - Complete hardware/software inventory
- 🔒 **Security Assessment** - Identifies vulnerabilities and risks
- 🎯 **Quick Wins** - AI-suggested immediate improvements
- 📝 **Documentation** - Auto-generated reports (MD, JSON, HTML)
- 🤖 **AI Analysis** - Local LLM-powered insights
- 📈 **Risk Scoring** - Quantified security posture

## Quick Start with UV

```bash
# Navigate to the scanner
cd 08-client-onboarding-scanner

# Scan a client network
uv run onboarding_scanner.py --client "Acme Corp" --network 192.168.1.0/24

# Generate specific output format
uv run onboarding_scanner.py --client "Acme Corp" --network 192.168.1.0/24 --output json

# Skip documentation generation
uv run onboarding_scanner.py --client "Acme Corp" --network 192.168.1.0/24 --no-docs
```

## Prerequisites

1. Install Ollama: https://ollama.com
2. Pull a model: `ollama pull gemma3`
3. Install Nmap (optional, for full scanning):
   - Windows: https://nmap.org/download.html
   - Linux: `sudo apt-get install nmap`
   - macOS: `brew install nmap`

## Configuration

Edit `config.yaml` to customize:

```yaml
# Scan settings
scan:
  network:
    ports: "22,80,443,3389,5900,5985,8080,8443"
    detect_os: true
    detect_services: true

# Security assessment
security:
  check_default_credentials: true
  check_open_ports: true
  check_ssl_certificates: true

# Documentation
documentation:
  output_dir: "./client_docs"
  formats:
    - "markdown"
    - "json"
    - "html"
```

## Usage Examples

### Basic Scan

```bash
uv run onboarding_scanner.py --client "Acme Corp" --network 192.168.1.0/24
```

### JSON Output Only

```bash
uv run onboarding_scanner.py --client "Globex" --network 10.0.0.0/24 --output json
```

### Multiple Networks

```bash
# Scan multiple ranges by running multiple times
uv run onboarding_scanner.py --client "Big Corp" --network 192.168.1.0/24
uv run onboarding_scanner.py --client "Big Corp" --network 192.168.2.0/24
```

## Output

### Console Summary

```
╭─────────────────────────────────────────────────────────────╮
│  📋 Client Onboarding Scanner                               │
│  Acme Corp - Onboarding Summary                              │
│  Risk Score: 42/100                                          │
╰─────────────────────────────────────────────────────────────╯

Discovered Devices: 23
┌────────────────┬───────────────┬─────────────────────┬──────┐
│ IP             │ Type          │ Services            │ Risk │
├────────────────┼───────────────┼─────────────────────┼──────┤
│ 192.168.1.1    │ router        │ ssh/22, http/80     │ 15   │
│ 192.168.1.10   │ windows_server│ rdp/3389, smb/445   │ 35   │
│ 192.168.1.50   │ workstation   │ rdp/3389            │ 10   │
└────────────────┴───────────────┴─────────────────────┴──────┘

Security Findings: 8
  CRITICAL: 0
  HIGH: 2
  MEDIUM: 4
  LOW: 2

Quick Wins: 3
  • Close Insecure Ports (Priority: 1, Effort: low)
  • Change Default Credentials (Priority: 1, Effort: low)
  • Database Backup Setup (Priority: 3, Effort: low)
```

### Generated Documentation

**Markdown** (`Acme_Corp_onboarding.md`):
- Executive summary
- Network overview
- Device inventory
- Security assessment
- Quick wins
- Recommendations

**JSON** (`Acme_Corp_onboarding.json`):
- Machine-readable format
- Full device details
- All security findings
- Complete quick win list

**HTML** (`Acme_Corp_onboarding.html`):
- Web-viewable report
- Styled tables
- Color-coded severity

## Device Types Detected

| Type | Detection Method |
|------|-------------------|
| web_server | HTTP/HTTPS ports open |
| database_server | MySQL/PostgreSQL ports |
| windows_server | RDP/SMB ports |
| linux_server | SSH port open |
| workstation | VNC/RDP detected |
| printer | Printer service detected |
| network_device | Router/gateway services |

## Security Checks

### Open Ports
- Telnet (23) - High risk
- FTP (21) - Medium risk
- RDP (3389) - Medium risk
- VNC (5900) - Medium risk
- SMB (445) - High risk
- WinRM (5985) - Medium risk

### Default Services
- MySQL (3306) - Check default credentials
- PostgreSQL (5432) - Check default user
- HTTP Alt (8080) - Check default configs

### Outdated Software
- Version checking against known CVEs
- End-of-life software detection

## Quick Wins Categories

1. **Security** (Priority 1)
   - Close insecure ports
   - Change default credentials
   - Apply security patches

2. **Performance** (Priority 2)
   - Web server optimization
   - Database tuning
   - Cache configuration

3. **Backup** (Priority 3)
   - Database backup setup
   - Configuration backups
   - Disaster recovery plan

## Risk Scoring

| Factor | Points |
|--------|--------|
| Critical vulnerability | 10 |
| High vulnerability | 7 |
| Medium vulnerability | 4 |
| Low vulnerability | 1 |
| Open risky port | 2 |
| Outdated OS | 5 |
| Weak SSL | 3 |

Score capped at 100.

## MSP Use Cases

- **New Client Onboarding** - Complete discovery and documentation
- **Security Audits** - Identify vulnerabilities and risks
- **Asset Inventory** - Build CMDB from discovered devices
- **Quick Wins** - Immediate value for new clients
- **Documentation** - Auto-generate client reports

## Integration

Use as a Python module:

```python
from onboarding_scanner import OnboardingScanner

scanner = OnboardingScanner()
profile = scanner.scan("Acme Corp", "192.168.1.0/24")

print(f"Devices: {len(profile.devices)}")
print(f"Risk Score: {profile.risk_score}")

# Generate documentation
scanner.generate_docs(profile)
```

## Troubleshooting

**Issue**: "nmap not found"
- Install Nmap: https://nmap.org/download.html
- Ensure nmap is in PATH

**Issue**: "Permission denied" when scanning
- Run with elevated privileges
- Some scans require root/admin

**Issue**: "Ollama not available"
- Run: `ollama serve`
- Pull model: `ollama pull gemma3`

**Issue**: Slow scanning
- Reduce port list in config
- Use smaller network ranges
- Increase timeout in config

## Best Practices

1. **Start with a small range** to test
2. **Run during off-hours** for large networks
3. **Review findings** before presenting to client
4. **Customize quick wins** for client needs
5. **Keep documentation** for compliance