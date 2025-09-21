# MCPify - Universal MCP Converter

🚀 **Transform any agentic framework into MCP-native tools with a beautiful CLI experience**

MCPify is a production-ready tool that converts existing agentic frameworks (LangGraph, CrewAI, AutoGen, OpenAI Assistants, Semantic Kernel, custom) into MCP (Model Context Protocol) native tools and servers.

## ✨ Features

- 🔍 **Auto-discovery**: Automatically scan Python projects and discover tools via decorators and type hints
- 🎯 **Smart Conversion**: Infer input/output models and generate MCP Tool JSON schemas
- 🌐 **Multi-Protocol**: Generate MCP servers with HTTP/stdio support
- 🧪 **Testing**: Built-in testing and conformance validation
- 📊 **Registry**: Publish and manage tools with versioning and RBAC
- 🛡️ **Governance**: Policy-based allow/deny lists with PII tagging
- 📈 **Observability**: Structured logging and OpenTelemetry integration
- 🎨 **Beautiful CLI**: Rich TUI with typer for an amazing developer experience

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/mcpify/mcpify.git
cd mcpify

# Quick install (recommended)
./install.sh

# Or with pip
pip install -r requirements.txt
pip install -e .

# For development
./install.sh --dev
# or
pip install -r requirements-dev.txt
pip install -e .
```

### Test Installation

```bash
# Test the installation
python3 test_mcpify.py

# Run the demo
python3 examples/demo.py

# Try the quickstart
python3 examples/quickstart.py
```

### Basic Usage

```bash
# Scan a project and convert to MCP
mcpify convert ./my-agent-project

# Start the generated MCP server
mcpify serve ./my-agent-project/mcp-server

# Publish to registry
mcpify publish ./my-agent-project/mcp-server --registry-url https://registry.example.com
```

### Interactive Mode

```bash
# Launch interactive CLI
mcpify interactive
```

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Source Code   │───▶│   MCPify Core    │───▶│   MCP Server    │
│   (Any Agent)   │    │   (Discovery)    │    │   (Generated)   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌──────────────────┐
                       │   Registry API   │
                       │   (FastAPI)      │
                       └──────────────────┘
```

## 📁 Project Structure

```
mcpify/
├── mcpify/                 # Core package
│   ├── core/              # Core conversion logic
│   ├── cli/               # CLI interface
│   ├── registry/          # Registry service
│   ├── templates/         # Code generation templates
│   └── utils/             # Utilities
├── tests/                 # Test suite
├── examples/              # Example projects
├── docs/                  # Documentation
└── docker/                # Container configuration
```

## 🛠️ Development

### Setup

```bash
# Clone and setup
git clone <repo-url>
cd mcpify
poetry install

# Install pre-commit hooks
pre-commit install

# Run tests
poetry run pytest

# Run linting
poetry run ruff check .
poetry run black .
poetry run mypy .
```

### Docker

```bash
# Build and run
docker-compose up --build

# Run registry only
docker-compose up registry
```

## 📚 Documentation

- [Quickstart Guide](docs/quickstart.md)
- [API Reference](docs/api.md)
- [Examples](examples/)
- [Contributing](CONTRIBUTING.md)

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guide](CONTRIBUTING.md) for details.

## 📄 License

MIT License - see [LICENSE](LICENSE) for details.

## 🙏 Acknowledgments

- Built with ❤️ using Python, Typer, Rich, FastAPI, and Pydantic
- Inspired by the Model Context Protocol specification
- Community-driven development
