# Changelog

All notable changes to the IT Companies AI Suite will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-03-23

### Added
- **Initial Release** with 10 AI-powered tools for IT companies and MSPs

#### Core Tools (Apps 1-5)
- **01-log-analyzer**: ML-powered log anomaly detection using Isolation Forest
- **02-ticket-triage-chatbot**: IT ticket classification and routing using gemma3 LLM
- **03-kb-rag-chatbot**: Knowledge base Q&A system with RAG and nomic-embed-text
- **04-network-anomaly-monitor**: Network scanning and anomaly detection
- **05-aiops-dashboard**: System metrics collection with AI-powered insights

#### Advanced Tools (Apps 6-10)
- **06-client-health-agent**: Orchestrates all tools and generates health reports
- **07-proactive-remediation-agent**: Auto-detects and fixes common IT issues
- **08-client-onboarding-scanner**: Automated discovery and documentation for new clients
- **09-alert-correlation-engine**: Reduces alert fatigue by correlating and prioritizing alerts
- **10-compliance-audit-agent**: HIPAA, PCI-DSS, SOC 2, GDPR compliance checking

### Features
- 100% local processing with Ollama and gemma3
- No data leaves your infrastructure
- Privacy-first design
- UV package manager support
- Comprehensive documentation
- Windows, macOS, Linux support

### Technical Details
- Python 3.10+ requirement
- Ollama integration for local LLM inference
- nomic-embed-text for RAG embeddings
- scikit-learn for ML-based anomaly detection
- Rich console output for beautiful terminal displays
- JSON, Markdown, and HTML report generation

---

## Version History

| Version | Date | Description |
|---------|------|-------------|
| 1.0.0 | 2026-03-23 | Initial release with 10 apps |

---

## Upgrade Guide

### From Previous Versions

This is the initial release. No upgrade path needed.

### Requirements

- Python 3.10 or higher
- Ollama with gemma3 model
- UV package manager (recommended)
- nmap (optional, for network scanning apps)

---

## Roadmap

### Planned for v1.1.0
- [ ] Web dashboard for all tools
- [ ] REST API for remote execution
- [ ] Slack/Teams integration for notifications
- [ ] Scheduled task execution
- [ ] Multi-language support

### Planned for v1.2.0
- [ ] Additional compliance frameworks (ISO 27001, NIST)
- [ ] Cloud resource monitoring
- [ ] Kubernetes integration
- [ ] Prometheus metrics export

### Planned for v2.0.0
- [ ] Distributed deployment
- [ ] Central management console
- [ ] Role-based access control
- [ ] Audit trail and compliance reporting

---

## Deprecation Policy

We follow semantic versioning:
- **Major version (X.0.0)**: Breaking changes
- **Minor version (0.X.0)**: New features, backward compatible
- **Patch version (0.0.X)**: Bug fixes, backward compatible

Deprecated features will be:
1. Announced in CHANGELOG
2. Marked with warnings in code
3. Removed in next major version

---

## Security Updates

Security vulnerabilities will be:
1. Fixed immediately
2. Released as patch versions
3. Documented in SECURITY.md
4. Announced via GitHub Security Advisories

---

[1.0.0]: https://github.com/hamishfromatech/it-ai-suite/releases/tag/v1.0.0