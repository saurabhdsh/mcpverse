# Contributing to MCPify

Thank you for your interest in contributing to MCPify! This document provides guidelines and information for contributors.

## 🚀 Quick Start

1. **Fork the repository** on GitHub
2. **Clone your fork** locally
3. **Set up development environment**:
   ```bash
   make dev-setup
   ```
4. **Make your changes** and test them
5. **Submit a pull request**

## 🛠️ Development Setup

### Prerequisites

- Python 3.11+
- Poetry (recommended) or pip
- Git

### Installation

```bash
# Clone the repository
git clone https://github.com/your-username/mcpify.git
cd mcpify

# Install with development dependencies
make install-dev

# Verify installation
make test
```

### Alternative Setup with Poetry

```bash
# Install Poetry if you haven't already
curl -sSL https://install.python-poetry.org | python3 -

# Install dependencies
poetry install

# Activate virtual environment
poetry shell

# Run tests
poetry run pytest
```

## 📁 Project Structure

```
mcpify/
├── mcpify/                 # Main package
│   ├── core/              # Core conversion logic
│   │   ├── converter.py   # Main converter class
│   │   ├── discovery.py   # Tool discovery engine
│   │   ├── generator.py   # MCP server generator
│   │   ├── schemas.py     # Pydantic models
│   │   └── templates/     # Jinja2 templates
│   ├── cli/               # CLI interface
│   │   ├── app.py         # Main CLI app
│   │   └── utils.py       # CLI utilities
│   ├── registry/          # Registry service
│   │   ├── app.py         # FastAPI app
│   │   ├── database.py    # Database layer
│   │   ├── models.py      # Registry models
│   │   ├── auth.py        # Authentication
│   │   └── analytics.py   # Analytics service
│   └── __init__.py
├── tests/                 # Test suite
├── examples/              # Example projects
├── scripts/               # Utility scripts
├── docker/                # Docker configuration
└── docs/                  # Documentation
```

## 🧪 Testing

### Running Tests

```bash
# Run all tests
make test

# Run tests with coverage
pytest --cov=mcpify --cov-report=html

# Run specific test file
pytest tests/test_discovery.py -v

# Run tests in watch mode
pytest-watch
```

### Test Structure

- **Unit tests**: Test individual functions and classes
- **Integration tests**: Test component interactions
- **End-to-end tests**: Test complete workflows

### Writing Tests

```python
def test_example():
    """Test example function."""
    # Arrange
    input_data = "test"
    
    # Act
    result = example_function(input_data)
    
    # Assert
    assert result == "expected_output"
```

## 🔍 Code Quality

### Linting and Formatting

```bash
# Run all linting
make lint

# Format code
make format

# Check types
mypy mcpify/
```

### Code Style

- **Python**: Follow PEP 8
- **Type hints**: Use type hints for all functions
- **Docstrings**: Use Google-style docstrings
- **Imports**: Sort imports with `isort`

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pre-commit install

# Run hooks manually
pre-commit run --all-files
```

## 📝 Documentation

### Writing Documentation

- **Code comments**: Explain complex logic
- **Docstrings**: Document all public functions
- **README**: Keep up to date
- **Examples**: Provide working examples

### Documentation Structure

```
docs/
├── quickstart.md      # Quick start guide
├── api.md            # API reference
├── examples/         # Example projects
└── contributing.md   # This file
```

## 🐛 Bug Reports

### Before Reporting

1. **Check existing issues** on GitHub
2. **Try the latest version**
3. **Reproduce the issue** with minimal code

### Bug Report Template

```markdown
**Bug Description**
A clear description of the bug.

**To Reproduce**
Steps to reproduce the behavior:
1. Run command '...'
2. See error

**Expected Behavior**
What you expected to happen.

**Environment**
- OS: [e.g., macOS, Linux, Windows]
- Python version: [e.g., 3.11.0]
- MCPify version: [e.g., 0.1.0]

**Additional Context**
Any other context about the problem.
```

## ✨ Feature Requests

### Before Requesting

1. **Check existing issues** and discussions
2. **Consider the project scope**
3. **Think about implementation**

### Feature Request Template

```markdown
**Feature Description**
A clear description of the feature.

**Use Case**
Why is this feature needed?

**Proposed Solution**
How would you like it to work?

**Alternatives**
Other solutions you've considered.

**Additional Context**
Any other context about the feature.
```

## 🔧 Pull Requests

### Before Submitting

1. **Create a feature branch** from `main`
2. **Write tests** for your changes
3. **Update documentation** if needed
4. **Run all checks** (`make check`)

### PR Template

```markdown
**Description**
Brief description of changes.

**Type of Change**
- [ ] Bug fix
- [ ] New feature
- [ ] Breaking change
- [ ] Documentation update

**Testing**
- [ ] Tests pass locally
- [ ] New tests added
- [ ] All checks pass

**Checklist**
- [ ] Code follows style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] No breaking changes (or documented)
```

### Review Process

1. **Automated checks** must pass
2. **Code review** by maintainers
3. **Testing** in different environments
4. **Documentation** review

## 🏗️ Architecture

### Core Components

- **Discovery**: Scans source code for tools
- **Converter**: Orchestrates discovery and generation
- **Generator**: Creates MCP servers from tools
- **Registry**: Manages and serves tools
- **CLI**: User interface

### Design Principles

- **Modularity**: Clear separation of concerns
- **Extensibility**: Easy to add new frameworks
- **Testability**: Comprehensive test coverage
- **Performance**: Efficient tool discovery
- **Usability**: Intuitive CLI interface

## 🚀 Release Process

### Version Numbering

- **Major**: Breaking changes
- **Minor**: New features
- **Patch**: Bug fixes

### Release Steps

1. **Update version** in `pyproject.toml`
2. **Update changelog**
3. **Create release branch**
4. **Run full test suite**
5. **Create GitHub release**
6. **Publish to PyPI**

## 🤝 Community

### Getting Help

- **GitHub Issues**: Bug reports and feature requests
- **Discussions**: General questions and ideas
- **Discord**: Real-time chat (if available)

### Code of Conduct

- **Be respectful** and inclusive
- **Be constructive** in feedback
- **Be patient** with newcomers
- **Be collaborative** in development

## 📋 Development Checklist

### Before Starting

- [ ] Read this contributing guide
- [ ] Set up development environment
- [ ] Run existing tests
- [ ] Understand project structure

### During Development

- [ ] Write tests first (TDD)
- [ ] Follow code style guidelines
- [ ] Update documentation
- [ ] Test with examples

### Before Submitting

- [ ] All tests pass
- [ ] Code is formatted
- [ ] Documentation is updated
- [ ] PR description is clear

## 🎯 Roadmap

### Short Term

- [ ] Improve error handling
- [ ] Add more framework support
- [ ] Enhance CLI experience
- [ ] Add more tests

### Long Term

- [ ] Web UI for registry
- [ ] Plugin system
- [ ] Advanced analytics
- [ ] Enterprise features

## 📞 Contact

- **Maintainer**: MCPify Team
- **Email**: team@mcpify.dev
- **GitHub**: @mcpify
- **Website**: https://mcpify.dev

---

Thank you for contributing to MCPify! 🎉
