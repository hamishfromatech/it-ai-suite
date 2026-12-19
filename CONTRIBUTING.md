# Contributing to IT Companies AI Suite

Thank you for your interest in contributing! This document provides guidelines and instructions for contributing.

## 🌟 Ways to Contribute

- **Bug Reports**: Submit issues for bugs you find
- **Feature Requests**: Suggest new features or improvements
- **Code Contributions**: Submit pull requests for bug fixes or features
- **Documentation**: Improve or add documentation
- **Testing**: Add tests or report test results

## 🐛 Bug Reports

Before submitting a bug report:

1. **Search existing issues** to avoid duplicates
2. **Test with the latest version** to ensure the bug still exists
3. **Gather information**:
   - OS and version
   - Python version
   - Ollama version
   - Model used (gemma3, etc.)
   - Steps to reproduce
   - Expected vs actual behavior
   - Error messages and logs

Submit issues using the [Bug Report template](.github/ISSUE_TEMPLATE/bug_report.md).

## 💡 Feature Requests

We welcome feature requests! Please:

1. **Check existing issues** for similar requests
2. **Describe the feature** clearly
3. **Explain the use case** - why is this needed?
4. **Provide examples** if possible

Submit features using the [Feature Request template](.github/ISSUE_TEMPLATE/feature_request.md).

## 🔧 Development Setup

### Prerequisites

- Python 3.10+
- [UV package manager](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com) with gemma3 model

### Setup

```bash
# Clone the repository
git clone https://github.com/hamishfromatech/it-ai-suite.git
cd it-ai-suite

# Install dependencies for an app
cd 01-log-analyzer
uv sync

# Run tests
uv run pytest

# Run the app
uv run log_analyzer.py --help
```

### Project Structure

```
it-companies/
├── pyproject.toml          # Workspace configuration
├── README.md               # Main documentation
├── LICENSE                 # MITNC-1.0 License
├── CONTRIBUTING.md         # This file
├── .gitignore              # Git ignore rules
├── .github/                # GitHub templates
│   ├── ISSUE_TEMPLATE/
│   └── PULL_REQUEST_TEMPLATE/
├── 01-log-analyzer/        # App 1
│   ├── log_analyzer.py     # Main script
│   ├── config.yaml         # Configuration
│   ├── pyproject.toml      # Dependencies
│   ├── requirements.txt    # Alternative deps
│   └── README.md           # App documentation
├── 02-ticket-triage-chatbot/
│   └── ...
└── 10-compliance-audit-agent/
    └── ...
```

## 📝 Code Style

- **Python**: Follow [PEP 8](https://peps.python.org/pep-0008/) style guide
- **Docstrings**: Use Google-style docstrings
- **Type Hints**: Add type hints for function parameters and returns
- **Comments**: Comment complex logic, not obvious code

### Example

```python
def analyze_logs(log_file: str, output: str = None) -> Dict[str, Any]:
    """Analyze log file for anomalies.
    
    Args:
        log_file: Path to the log file to analyze.
        output: Optional path to save results.
    
    Returns:
        Dictionary containing analysis results.
    
    Raises:
        FileNotFoundError: If log_file doesn't exist.
    """
    # Implementation
    pass
```

## 🧪 Testing

### Running Tests

```bash
# Run tests for a specific app
cd 01-log-analyzer
uv run pytest

# Run with coverage
uv run pytest --cov=.

# Run specific test
uv run pytest tests/test_analyzer.py
```

### Writing Tests

- Place tests in `tests/` directory
- Name test files `test_*.py`
- Use pytest framework
- Aim for >80% code coverage

```python
# tests/test_analyzer.py
import pytest
from log_analyzer import LogAnalyzer

def test_analyze_empty_file():
    """Test analyzing an empty log file."""
    analyzer = LogAnalyzer()
    result = analyzer.analyze("empty.log")
    assert result["anomalies"] == []

def test_analyze_syslog():
    """Test analyzing syslog format."""
    analyzer = LogAnalyzer()
    result = analyzer.analyze("tests/fixtures/syslog.log")
    assert len(result["entries"]) > 0
```

## 📦 Pull Request Process

1. **Fork the repository** and create your branch from `main`
2. **Make your changes** following code style guidelines
3. **Add tests** for new functionality
4. **Update documentation** if needed
5. **Run tests** to ensure everything passes
6. **Submit a pull request** using the PR template

### PR Checklist

- [ ] Code follows PEP 8 style
- [ ] Tests pass locally
- [ ] New tests added for new features
- [ ] Documentation updated
- [ ] Commit messages are clear
- [ ] PR description explains changes

### Commit Messages

Use clear, descriptive commit messages:

```
feat: Add support for custom log patterns

- Add pattern parameter to LogAnalyzer
- Update config.yaml with pattern examples
- Add tests for custom patterns
- Update README with usage examples

Fixes #123
```

## 🏗️ Adding a New App

To add a new app to the suite:

1. Create directory: `XX-app-name/` (use next number)
2. Add required files:
   - `app_name.py` - Main script
   - `config.yaml` - Configuration
   - `pyproject.toml` - Dependencies
   - `requirements.txt` - Alternative deps
   - `README.md` - Documentation
3. Update root `pyproject.toml` workspace members
4. Add entry to main `README.md` apps table
5. Create tests in `tests/` directory

### Template pyproject.toml

```toml
[project]
name = "app-name"
version = "0.1.0"
description = "Brief description"
readme = "README.md"
requires-python = ">=3.10"
dependencies = [
    "ollama>=0.1.0",
    "pyyaml>=6.0",
]

[project.scripts]
app-name = "app_name:main"

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["."]
```

## 📋 Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Accept constructive criticism
- Focus on what's best for the community
- Show empathy towards others

## ❓ Questions?

- Open a [Discussion](https://github.com/hamishfromatech/it-ai-suite/discussions) for questions
- Check [Documentation](README.md) first
- Review [Issues](https://github.com/hamishfromatech/it-ai-suite/issues) for similar questions

## 📄 License

By contributing, you agree that your contributions will be licensed under the [MIT + No Claude License (MITNC-1.0)](LICENSE).

---

Thank you for contributing! 🎉