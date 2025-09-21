#!/bin/bash
# MCPify Installation Script

set -e

echo "🚀 Installing MCPify - Universal MCP Converter"
echo "=============================================="

# Check Python version
python_version=$(python3 --version 2>&1 | cut -d' ' -f2 | cut -d'.' -f1,2)
required_version="3.11"

if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "❌ Python 3.11+ is required. Found: $python_version"
    echo "Please install Python 3.11 or later and try again."
    exit 1
fi

echo "✅ Python version: $python_version"

# Check if pip is available
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is not available. Please install pip and try again."
    exit 1
fi

echo "✅ pip3 is available"

# Install dependencies
echo "📦 Installing dependencies..."

# Install core dependencies
pip3 install typer[all] rich fastapi uvicorn pydantic structlog pyyaml httpx click jinja2 libcst

# Install optional dependencies
pip3 install opentelemetry-api opentelemetry-sdk opentelemetry-instrumentation-fastapi opentelemetry-instrumentation-requests

# Install development dependencies (optional)
if [ "$1" = "--dev" ]; then
    echo "🔧 Installing development dependencies..."
    pip3 install pytest pytest-cov pytest-asyncio ruff black mypy pre-commit
fi

# Install MCPify in development mode
echo "🔧 Installing MCPify in development mode..."
pip3 install -e .

echo ""
echo "✅ Installation complete!"
echo ""
echo "🎯 Next steps:"
echo "1. Test the installation: python3 test_mcpify.py"
echo "2. Run the demo: python3 examples/demo.py"
echo "3. Try the CLI: python3 -m mcpify --help"
echo "4. Start the registry: python3 scripts/run_registry.py"
echo ""
echo "📚 Documentation:"
echo "- Getting Started: GETTING_STARTED.md"
echo "- Contributing: CONTRIBUTING.md"
echo "- Examples: examples/"
echo ""
echo "🎉 Happy converting!"
