# Getting Started with MCPify

Welcome to MCPify - the Universal MCP Converter! This guide will help you get up and running quickly.

## 🚀 Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/mcpify/mcpify.git
cd mcpify

# Install with development dependencies
make install-dev

# Or with pip
pip install -e .
```

### First Conversion

```bash
# Convert the example LangGraph project
python -m mcpify convert examples/langgraph_example.py --output ./my-mcp-server

# Start the generated MCP server
cd my-mcp-server && python server.py
```

## 📖 What is MCPify?

MCPify is a production-ready tool that converts existing agentic frameworks into MCP (Model Context Protocol) native tools and servers. It supports:

- **LangGraph** - Multi-agent workflows
- **CrewAI** - Collaborative AI agents
- **AutoGen** - Multi-agent conversations
- **OpenAI Assistants** - Function calling
- **Semantic Kernel** - Microsoft's AI framework
- **Custom frameworks** - Your own tool decorators

## 🎯 Key Features

- 🔍 **Auto-discovery**: Automatically scan Python projects and discover tools
- 🎯 **Smart Conversion**: Infer input/output models and generate MCP Tool JSON schemas
- 🌐 **Multi-Protocol**: Generate MCP servers with HTTP/stdio support
- 🧪 **Testing**: Built-in testing and conformance validation
- 📊 **Registry**: Publish and manage tools with versioning and RBAC
- 🛡️ **Governance**: Policy-based allow/deny lists with PII tagging
- 📈 **Observability**: Structured logging and OpenTelemetry integration
- 🎨 **Beautiful CLI**: Rich TUI with typer for an amazing developer experience

## 🛠️ Basic Usage

### 1. Convert a Project

```bash
# Basic conversion
mcpify convert ./my-agent-project

# With specific framework
mcpify convert ./my-project --framework langgraph

# With custom output directory
mcpify convert ./my-project --output ./mcp-server --name "my-server"

# With HTTP protocol
mcpify convert ./my-project --protocol http --port 8080
```

### 2. Discover Tools

```bash
# Just discover tools without generating server
mcpify discover ./my-project

# With framework detection
mcpify discover ./my-project --framework crewai

# Export discovered tools
mcpify discover ./my-project --output tools.json
```

### 3. Start MCP Server

```bash
# Start generated server
mcpify serve ./mcp-server

# With HTTP protocol
mcpify serve ./mcp-server --protocol http --port 8080
```

### 4. Validate Tools

```bash
# Validate discovered tools
mcpify validate ./my-project

# With governance policy
mcpify validate ./my-project --governance policy.yaml
```

## 📁 Project Structure

After conversion, you'll get a complete MCP server:

```
my-mcp-server/
├── server.py              # Main MCP server
├── requirements.txt       # Python dependencies
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose setup
├── .env                  # Environment variables
├── mcp_config.json       # MCP configuration
├── README.md             # Generated documentation
├── schemas/              # Tool schemas
│   ├── tool1.json
│   └── tool2.json
└── metadata.json         # Conversion metadata
```

## 🔧 Advanced Usage

### Governance Policies

Create a `governance.yaml` file:

```yaml
allow_frameworks:
  - langgraph
  - crewai
deny_frameworks:
  - autogen
require_pii_tags: true
max_tools_per_project: 10
allow_patterns:
  - "search_*"
  - "analyze_*"
deny_patterns:
  - "*_internal"
  - "*_debug"
```

Use with conversion:

```bash
mcpify convert ./my-project --governance governance.yaml
```

### Custom Templates

MCPify uses Jinja2 templates for code generation. You can customize them:

```bash
# Create custom templates directory
mkdir -p ./custom-templates

# Copy default templates
cp -r mcpify/core/templates/* ./custom-templates/

# Edit templates as needed
# Then use with conversion
mcpify convert ./my-project --templates ./custom-templates
```

### Registry Integration

Start the registry service:

```bash
# Start registry
python scripts/run_registry.py

# Or with Docker
docker-compose up mcpify-registry
```

Publish tools to registry:

```bash
# Publish tools
mcpify publish ./mcp-server --registry-url http://localhost:8000
```

## 🧪 Examples

### LangGraph Example

```python
# tools.py
def tool(name: str, description: str = ""):
    def decorator(func):
        func._tool_name = name
        func._tool_description = description
        return func
    return decorator

@tool("search_web", "Search the web for information")
def search_web(query: str, max_results: int = 5) -> dict:
    """Search the web for information about a given query."""
    return {
        "query": query,
        "results": [f"Result {i+1}" for i in range(min(max_results, 3))],
        "total_results": min(max_results, 3)
    }
```

Convert to MCP:

```bash
mcpify convert ./tools.py --framework langgraph
```

### CrewAI Example

```python
# agents.py
def agent(name: str, role: str, goal: str):
    def decorator(func):
        func._agent_name = name
        func._agent_role = role
        func._agent_goal = goal
        return func
    return decorator

@agent("researcher", "Research Specialist", "Conduct thorough research")
def research_agent(topic: str, depth: str = "basic") -> dict:
    """Research agent that conducts research on a given topic."""
    return {
        "topic": topic,
        "depth": depth,
        "sources": [f"Source {i+1}" for i in range(3)],
        "findings": [f"Finding {i+1}" for i in range(3)]
    }
```

Convert to MCP:

```bash
mcpify convert ./agents.py --framework crewai
```

## 🐳 Docker Usage

### Build and Run

```bash
# Build Docker images
make docker-build

# Run with Docker Compose
make docker-run

# Run registry only
docker-compose up mcpify-registry
```

### Custom Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "server.py"]
```

## 🧪 Testing

### Run Tests

```bash
# Run all tests
make test

# Run with coverage
pytest --cov=mcpify --cov-report=html

# Run specific test
pytest tests/test_discovery.py -v
```

### Test Your Conversion

```bash
# Test the generated server
cd my-mcp-server
python -m pytest tests/

# Test with MCP client
python -c "
import asyncio
from mcp import ClientSession, StdioServerParameters

async def test():
    async with ClientSession(StdioServerParameters(command='python', args=['server.py'])) as session:
        tools = await session.list_tools()
        print(f'Found {len(tools)} tools')
        for tool in tools:
            print(f'- {tool.name}: {tool.description}')

asyncio.run(test())
"
```

## 🔍 Troubleshooting

### Common Issues

1. **No tools discovered**
   - Check that your functions have proper decorators
   - Verify the framework is correctly specified
   - Ensure functions have docstrings

2. **Import errors**
   - Install required dependencies: `pip install -r requirements.txt`
   - Check Python version (3.11+ required)

3. **MCP server won't start**
   - Check that all dependencies are installed
   - Verify the server.py file is executable
   - Check logs for specific errors

### Debug Mode

```bash
# Enable verbose logging
mcpify convert ./my-project --verbose

# Check generated files
ls -la ./mcp-server/

# Test individual components
python -c "from mcpify.core.discovery import ToolDiscovery; print('Discovery works')"
```

## 📚 Next Steps

1. **Explore Examples**: Check out the `examples/` directory
2. **Read Documentation**: See `docs/` for detailed guides
3. **Join Community**: GitHub Discussions for questions
4. **Contribute**: See `CONTRIBUTING.md` for guidelines

## 🆘 Getting Help

- **Documentation**: [GitHub Wiki](https://github.com/mcpify/mcpify/wiki)
- **Issues**: [GitHub Issues](https://github.com/mcpify/mcpify/issues)
- **Discussions**: [GitHub Discussions](https://github.com/mcpify/mcpify/discussions)
- **Email**: team@mcpify.dev

## 🎉 Congratulations!

You've successfully set up MCPify! Try converting your first project:

```bash
# Run the quickstart example
python examples/quickstart.py

# Or try the demo
python examples/demo.py
```

Happy converting! 🚀
