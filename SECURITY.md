# Security Policy

## 🔒 Security Overview

This project processes sensitive IT operations data including:
- System logs
- Network configurations
- User tickets
- Compliance data

All processing is done **100% locally** using Ollama with gemma3. No data is sent to external services.

## 🛡️ Supported Versions

| Version | Supported | Security Updates |
| ------- | --------- | ---------------- |
| 1.0.x   | ✅ Yes    | Active           |
| < 1.0   | ❌ No     | End of life      |

## 🐛 Reporting a Vulnerability

**Please do NOT report security vulnerabilities through public GitHub issues.**

### How to Report

1. **Email**: Send details to security@it-companies.ai (if available)
2. **GitHub Security**: Use [GitHub Security Advisories](https://github.com/it-companies/ai-suite/security/advisories)
3. **Private Report**: Use GitHub's private vulnerability reporting feature

### What to Include

- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Affected versions
- Suggested fix (if available)

### Response Timeline

- **Initial Response**: Within 48 hours
- **Triage**: Within 7 days
- **Fix Development**: Depends on severity
- **Release**: Security patches released ASAP

## 🔐 Security Best Practices

### For Users

1. **Keep Ollama Updated**
   ```bash
   # Check Ollama version
   ollama --version
   
   # Update Ollama
   # macOS/Linux
   curl -fsSL https://ollama.com/install.sh | sh
   
   # Windows: Download latest from ollama.com
   ```

2. **Secure Model Files**
   - Models are stored locally in `~/.ollama`
   - Ensure proper file permissions
   - Don't share model files publicly

3. **Protect Configuration Files**
   ```bash
   # Set proper permissions
   chmod 600 config.yaml
   
   # Don't commit secrets
   # Add to .gitignore:
   # .env
   # *_secrets.yaml
   # *_private.yaml
   ```

4. **Network Security**
   - Apps that scan networks (04, 08) should only be used on authorized networks
   - Don't expose Ollama API to public networks
   - Use firewall rules to restrict access

5. **Data Privacy**
   - Logs may contain sensitive information
   - Knowledge bases may contain confidential data
   - Compliance reports contain audit data
   - Ensure proper data retention policies

### For Developers

1. **Input Validation**
   - All user inputs are validated
   - File paths are sanitized
   - Commands are escaped properly

2. **Dependency Security**
   ```bash
   # Check for vulnerabilities
   uv pip audit
   
   # Update dependencies
   uv sync --upgrade
   ```

3. **Code Security**
   - No hardcoded credentials
   - No external API calls (except Ollama)
   - All file operations use safe paths
   - SQL injection prevention (if applicable)

4. **Secrets Management**
   - Use environment variables for secrets
   - Never commit `.env` files
   - Use `.env.example` for templates

## ⚠️ Known Security Considerations

### 1. Local LLM Processing
- **Risk**: LLM outputs may be unpredictable
- **Mitigation**: Validate all LLM outputs before use
- **Impact**: Low (local processing only)

### 2. Network Scanning (Apps 04, 08)
- **Risk**: May trigger security alerts on networks
- **Mitigation**: Only scan authorized networks
- **Impact**: Medium (requires authorization)

### 3. Log Analysis (App 01)
- **Risk**: Logs may contain sensitive data
- **Mitigation**: Implement data retention policies
- **Impact**: Medium (data privacy)

### 4. Remediation Actions (App 07)
- **Risk**: Auto-remediation may cause unintended changes
- **Mitigation**: Use `--dry-run` and `--interactive` modes
- **Impact**: High (system changes)

### 5. Compliance Data (App 10)
- **Risk**: Compliance reports contain audit data
- **Mitigation**: Secure report storage and transmission
- **Impact**: High (regulatory compliance)

## 🔧 Security Configuration

### Recommended Settings

```yaml
# config.yaml security settings
security:
  # Enable audit logging
  audit_logging: true
  
  # Restrict API access
  api:
    enabled: false  # Disable external API
    host: "127.0.0.1"  # Localhost only
    auth_required: true
  
  # Data retention
  retention:
    logs_days: 30
    reports_days: 90
  
  # Remediation safety
  remediation:
    auto_remediate: false  # Require approval
    human_in_loop: true
    blacklist:
      - "rm -rf /"
      - "dd if="
      - "mkfs"
```

### Environment Variables

```bash
# .env (never commit this file)
OLLAMA_HOST=http://localhost:11434
LOG_LEVEL=INFO
AUDIT_LOG_PATH=/var/log/ai-suite/audit.log
```

## 📋 Security Checklist

Before deploying in production:

- [ ] Ollama is updated to latest version
- [ ] Models are downloaded from official sources
- [ ] Configuration files have proper permissions (600)
- [ ] No secrets in configuration files
- [ ] Audit logging is enabled
- [ ] Network scanning is authorized
- [ ] Data retention policies are defined
- [ ] Remediation requires human approval
- [ ] Compliance reports are secured
- [ ] Regular security updates are scheduled

## 🔄 Security Updates

Security updates are released as:
- **Patch versions** (e.g., 1.0.1 → 1.0.2) for fixes
- **Advisories** published on GitHub Security
- **Announcements** in CHANGELOG.md

Subscribe to GitHub Security Advisories for notifications.

## 📞 Contact

For security concerns:
- **Website**: [theatechcorporation.com](https://theatechcorporation.com)
- **Email**: security@theatechcorporation.com
- **GitHub**: [Security Advisories](https://github.com/hamishfromatech/it-ai-suite/security)

---

**Last Updated**: March 2026