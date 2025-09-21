#!/usr/bin/env python3
"""
Demo script for MCPify CLI.
This script demonstrates how to use MCPify programmatically.
"""

import asyncio
import tempfile
from pathlib import Path
from mcpify.core.converter import MCPConverter
from mcpify.core.schemas import GovernancePolicy


async def demo_langgraph_conversion():
    """Demo converting a LangGraph project."""
    print("🚀 MCPify Demo - LangGraph Conversion")
    print("=" * 50)
    
    # Create a temporary directory for the demo
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir)
        
        # Create a simple LangGraph project
        project_dir = temp_path / "langgraph_project"
        project_dir.mkdir()
        
        # Create a simple tool file
        tool_file = project_dir / "tools.py"
        tool_file.write_text('''
def tool(name: str, description: str = ""):
    """Simple tool decorator."""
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

@tool("analyze_text", "Analyze text for sentiment")
def analyze_text(text: str, language: str = "en") -> dict:
    """Analyze text for sentiment and key topics."""
    return {
        "text": text,
        "language": language,
        "sentiment": "positive",
        "confidence": 0.85
    }
''')
        
        print(f"📁 Created project at: {project_dir}")
        
        # Initialize converter
        converter = MCPConverter()
        
        # Discover tools
        print("\n🔍 Discovering tools...")
        tools = converter.discovery.discover_tools(project_dir, "langgraph")
        print(f"Found {len(tools)} tools:")
        for tool in tools:
            print(f"  - {tool.name}: {tool.description}")
        
        # Convert to MCP server
        print("\n🔄 Converting to MCP server...")
        output_dir = temp_path / "mcp_server"
        
        metadata = converter.convert_project(
            source_path=project_dir,
            output_dir=output_dir,
            server_name="langgraph-demo-server",
            server_description="Demo MCP server for LangGraph tools",
            framework="langgraph",
            protocol="stdio"
        )
        
        print(f"✅ MCP server generated at: {output_dir}")
        print(f"📊 Metadata: {metadata.total_tools} tools, {metadata.framework} framework")
        
        # Show generated files
        print("\n📄 Generated files:")
        for file_path in output_dir.rglob("*"):
            if file_path.is_file():
                print(f"  - {file_path.relative_to(output_dir)}")
        
        # Show server.py content (first 20 lines)
        server_file = output_dir / "server.py"
        if server_file.exists():
            print(f"\n📝 Server.py preview (first 20 lines):")
            with open(server_file, 'r') as f:
                lines = f.readlines()[:20]
                for i, line in enumerate(lines, 1):
                    print(f"  {i:2d}: {line.rstrip()}")
                if len(lines) == 20:
                    print("  ... (truncated)")


async def demo_governance_policy():
    """Demo using governance policies."""
    print("\n\n🛡️ MCPify Demo - Governance Policy")
    print("=" * 50)
    
    # Create governance policy
    policy = GovernancePolicy(
        allow_frameworks=["langgraph", "crewai"],
        deny_frameworks=["autogen"],
        require_pii_tags=True,
        max_tools_per_project=5
    )
    
    print("📋 Governance Policy:")
    print(f"  - Allowed frameworks: {policy.allow_frameworks}")
    print(f"  - Denied frameworks: {policy.deny_frameworks}")
    print(f"  - Require PII tags: {policy.require_pii_tags}")
    print(f"  - Max tools per project: {policy.max_tools_per_project}")
    
    # Initialize converter with policy
    converter = MCPConverter(policy)
    
    # Test tool validation
    from mcpify.core.schemas import MCPTool
    
    # Valid tool
    valid_tool = MCPTool(
        name="test_tool",
        description="Test tool",
        input_schema={"type": "object", "properties": {}},
        framework="langgraph",
        pii_handling="anonymize"
    )
    
    # Invalid tool (no PII handling)
    invalid_tool = MCPTool(
        name="test_tool2",
        description="Test tool 2",
        input_schema={"type": "object", "properties": {}},
        framework="langgraph"
    )
    
    print("\n🧪 Testing tool validation:")
    errors = converter.validate_tools([valid_tool])
    print(f"  - Valid tool: {len(errors)} errors")
    
    errors = converter.validate_tools([invalid_tool])
    print(f"  - Invalid tool: {len(errors)} errors")
    for error in errors:
        print(f"    - {error}")


async def demo_registry_export():
    """Demo exporting tools to registry."""
    print("\n\n📦 MCPify Demo - Registry Export")
    print("=" * 50)
    
    # Create sample tools
    from mcpify.core.schemas import MCPTool
    
    tools = [
        MCPTool(
            name="search_web",
            description="Search the web for information",
            input_schema={
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "max_results": {"type": "integer", "description": "Maximum results"}
                },
                "required": ["query"]
            },
            framework="langgraph",
            tags=["search", "web"],
            version="1.0.0"
        ),
        MCPTool(
            name="analyze_text",
            description="Analyze text for sentiment",
            input_schema={
                "type": "object",
                "properties": {
                    "text": {"type": "string", "description": "Text to analyze"},
                    "language": {"type": "string", "description": "Language code"}
                },
                "required": ["text"]
            },
            framework="langgraph",
            tags=["analysis", "nlp"],
            version="1.0.0"
        )
    ]
    
    # Export to registry
    converter = MCPConverter()
    
    with tempfile.TemporaryDirectory() as temp_dir:
        registry_file = Path(temp_dir) / "registry.json"
        converter.export_tool_registry(tools, registry_file)
        
        print(f"📄 Exported registry to: {registry_file}")
        
        # Show registry content
        import json
        with open(registry_file, 'r') as f:
            registry_data = json.load(f)
        
        print(f"📊 Registry contains {registry_data['total_tools']} tools")
        print("🔧 Tools:")
        for tool_data in registry_data["tools"]:
            print(f"  - {tool_data['name']}: {tool_data['description']}")
            print(f"    Framework: {tool_data['framework']}")
            print(f"    Tags: {', '.join(tool_data.get('tags', []))}")


async def main():
    """Run all demos."""
    print("🎯 MCPify - Universal MCP Converter Demo")
    print("=" * 60)
    
    try:
        await demo_langgraph_conversion()
        await demo_governance_policy()
        await demo_registry_export()
        
        print("\n\n🎉 Demo completed successfully!")
        print("\nNext steps:")
        print("1. Try the CLI: mcpify --help")
        print("2. Convert a real project: mcpify convert ./my-project")
        print("3. Start the registry: mcpify registry start")
        
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(main())
