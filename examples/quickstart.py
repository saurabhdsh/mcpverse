#!/usr/bin/env python3
"""
MCPify Quick Start Example
This script demonstrates the complete MCPify workflow.
"""

import asyncio
import tempfile
from pathlib import Path
from mcpify.core.converter import MCPConverter
from mcpify.core.schemas import GovernancePolicy


def create_sample_project(project_dir: Path) -> None:
    """Create a sample project with tools."""
    
    # Create a LangGraph-style project
    (project_dir / "src").mkdir()
    
    # Main tools file
    tools_file = project_dir / "src" / "tools.py"
    tools_file.write_text('''
"""
Sample tools for MCPify conversion.
"""

def tool(name: str, description: str = ""):
    """Simple tool decorator."""
    def decorator(func):
        func._tool_name = name
        func._tool_description = description
        return func
    return decorator

@tool("weather", "Get current weather for a location")
def get_weather(location: str, units: str = "celsius") -> dict:
    """
    Get current weather information for a location.
    
    Args:
        location: City name or coordinates
        units: Temperature units (celsius, fahrenheit)
        
    Returns:
        Dictionary with weather data
    """
    # Mock weather data
    return {
        "location": location,
        "temperature": 22 if units == "celsius" else 72,
        "units": units,
        "condition": "sunny",
        "humidity": 65,
        "wind_speed": 10
    }

@tool("translate", "Translate text between languages")
def translate_text(text: str, target_language: str, source_language: str = "auto") -> dict:
    """
    Translate text from one language to another.
    
    Args:
        text: Text to translate
        target_language: Target language code (e.g., 'es', 'fr')
        source_language: Source language code or 'auto'
        
    Returns:
        Dictionary with translation results
    """
    # Mock translation
    return {
        "original_text": text,
        "translated_text": f"[{target_language}] {text}",
        "source_language": source_language,
        "target_language": target_language,
        "confidence": 0.95
    }

@tool("summarize", "Summarize text content")
def summarize_text(text: str, max_length: int = 100) -> dict:
    """
    Create a summary of the given text.
    
    Args:
        text: Text to summarize
        max_length: Maximum length of summary
        
    Returns:
        Dictionary with summary
    """
    # Simple word-based summarization
    words = text.split()
    summary_words = words[:max_length//5]  # Rough estimation
    summary = " ".join(summary_words)
    
    if len(words) > max_length//5:
        summary += "..."
    
    return {
        "original_text": text,
        "summary": summary,
        "original_length": len(words),
        "summary_length": len(summary.split()),
        "compression_ratio": len(summary.split()) / len(words)
    }
''')
    
    # Create a README
    readme_file = project_dir / "README.md"
    readme_file.write_text('''
# Sample Project

This is a sample project demonstrating MCPify conversion.

## Tools

- **weather**: Get current weather information
- **translate**: Translate text between languages  
- **summarize**: Summarize text content

## Usage

```python
from src.tools import get_weather, translate_text, summarize_text

# Get weather
weather = get_weather("New York", "celsius")

# Translate text
translation = translate_text("Hello world", "es")

# Summarize text
summary = summarize_text("This is a very long text...")
```
''')
    
    # Create requirements
    requirements_file = project_dir / "requirements.txt"
    requirements_file.write_text("requests>=2.28.0\n")


async def main():
    """Main quickstart example."""
    print("🚀 MCPify Quick Start Example")
    print("=" * 50)
    
    # Create temporary project
    with tempfile.TemporaryDirectory() as temp_dir:
        project_path = Path(temp_dir) / "sample_project"
        project_path.mkdir()
        
        print(f"📁 Created sample project at: {project_path}")
        
        # Create sample project
        create_sample_project(project_path)
        print("✅ Sample project created with 3 tools")
        
        # Step 1: Discover tools
        print("\n🔍 Step 1: Discovering tools...")
        converter = MCPConverter()
        tools = converter.discovery.discover_tools(project_path, "langgraph")
        
        print(f"Found {len(tools)} tools:")
        for tool in tools:
            print(f"  - {tool.name}: {tool.description}")
            print(f"    Framework: {tool.framework}")
            print(f"    Input params: {len(tool.input_schema.get('properties', {}))}")
        
        # Step 2: Validate tools
        print("\n✅ Step 2: Validating tools...")
        errors = converter.validate_tools(tools)
        if errors:
            print(f"Validation errors: {errors}")
        else:
            print("All tools are valid!")
        
        # Step 3: Convert to MCP server
        print("\n🔄 Step 3: Converting to MCP server...")
        output_dir = Path(temp_dir) / "mcp_server"
        
        metadata = converter.convert_project(
            source_path=project_path,
            output_dir=output_dir,
            server_name="sample-mcp-server",
            server_description="Sample MCP server with weather, translation, and summarization tools",
            framework="langgraph",
            protocol="stdio",
            author="MCPify Demo"
        )
        
        print(f"✅ MCP server generated at: {output_dir}")
        print(f"📊 Generated {metadata.total_tools} tools for {metadata.framework} framework")
        
        # Step 4: Show generated files
        print("\n📄 Step 4: Generated files:")
        for file_path in sorted(output_dir.rglob("*")):
            if file_path.is_file():
                size = file_path.stat().st_size
                print(f"  - {file_path.name} ({size} bytes)")
        
        # Step 5: Show server.py preview
        server_file = output_dir / "server.py"
        if server_file.exists():
            print(f"\n📝 Step 5: Server.py preview (first 30 lines):")
            with open(server_file, 'r') as f:
                lines = f.readlines()[:30]
                for i, line in enumerate(lines, 1):
                    print(f"  {i:2d}: {line.rstrip()}")
                if len(lines) == 30:
                    print("  ... (truncated)")
        
        # Step 6: Test with governance policy
        print(f"\n🛡️ Step 6: Testing with governance policy...")
        policy = GovernancePolicy(
            allow_frameworks=["langgraph"],
            require_pii_tags=False,
            max_tools_per_project=10
        )
        
        converter_with_policy = MCPConverter(policy)
        filtered_tools = converter_with_policy.discovery.discover_tools(project_path, "langgraph")
        print(f"Tools after governance filtering: {len(filtered_tools)}")
        
        # Step 7: Export to registry
        print(f"\n📦 Step 7: Exporting to registry...")
        registry_file = Path(temp_dir) / "registry.json"
        converter.export_tool_registry(tools, registry_file)
        
        import json
        with open(registry_file, 'r') as f:
            registry_data = json.load(f)
        
        print(f"Exported {registry_data['total_tools']} tools to registry")
        
        # Step 8: Show next steps
        print(f"\n🎉 Step 8: Next steps!")
        print("=" * 30)
        print("1. Start the MCP server:")
        print(f"   cd {output_dir} && python server.py")
        print()
        print("2. Test with MCP client:")
        print("   python -c \"from mcpify.examples.demo import main; import asyncio; asyncio.run(main())\"")
        print()
        print("3. Try the CLI:")
        print("   python -m mcpify convert ./your-project --output ./mcp-server")
        print()
        print("4. Start the registry:")
        print("   python scripts/run_registry.py")
        print()
        print("🎯 MCPify Quick Start Complete!")


if __name__ == "__main__":
    asyncio.run(main())
