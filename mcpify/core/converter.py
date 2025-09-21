"""Main MCP converter orchestrating discovery and generation."""

import json
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Union

import structlog
from pydantic import BaseModel

from mcpify.core.discovery import ToolDiscovery
from mcpify.core.generator import MCPGenerator
from mcpify.core.schemas import (
    MCPConfig,
    MCPTool,
    MCPToolMetadata,
    GovernancePolicy,
)

logger = structlog.get_logger(__name__)


class MCPConverter:
    """Main converter class that orchestrates tool discovery and MCP server generation."""

    def __init__(
        self, 
        governance_policy: Optional[GovernancePolicy] = None,
        templates_dir: Optional[Path] = None
    ):
        """Initialize converter with optional governance policy and templates."""
        self.discovery = ToolDiscovery(governance_policy)
        self.generator = MCPGenerator(templates_dir)
        self.governance_policy = governance_policy

    def convert_project(
        self,
        source_path: Union[str, Path],
        output_dir: Union[str, Path],
        server_name: Optional[str] = None,
        server_description: Optional[str] = None,
        framework: Optional[str] = None,
        protocol: str = "stdio",
        host: str = "localhost",
        port: int = 8000,
        author: Optional[str] = None,
        observability: bool = True,
        logging_level: str = "INFO"
    ) -> MCPToolMetadata:
        """Convert a project to MCP server."""
        source_path = Path(source_path)
        output_dir = Path(output_dir)
        
        logger.info(f"Converting project {source_path} to MCP server")
        
        # Discover tools
        tools = self.discovery.discover_tools(source_path, framework)
        
        if not tools:
            logger.warning(f"No tools discovered in {source_path}")
            return MCPToolMetadata(
                project_name=source_path.name,
                project_version="1.0.0",
                framework=framework or "unknown",
                tools=[],
                generated_at=datetime.now().isoformat(),
                mcpify_version="0.1.0",
                total_tools=0,
            )
        
        # Determine server name
        if not server_name:
            server_name = f"{source_path.name}-mcp-server"
        
        # Determine description
        if not server_description:
            server_description = f"MCP server for {source_path.name} with {len(tools)} tools"
        
        # Create MCP configuration
        config = MCPConfig(
            server_name=server_name,
            server_version="1.0.0",
            description=server_description,
            author=author or "MCPify",
            protocol=protocol,
            host=host,
            port=port,
            tools=tools,
            governance=self.governance_policy,
            observability=observability,
            logging_level=logging_level,
        )
        
        # Generate MCP server
        server_dir = self.generator.generate_server(config, output_dir)
        
        # Create metadata
        metadata = MCPToolMetadata(
            project_name=source_path.name,
            project_version="1.0.0",
            framework=framework or self._detect_framework(tools),
            tools=tools,
            generated_at=datetime.now().isoformat(),
            mcpify_version="0.1.0",
            total_tools=len(tools),
        )
        
        # Save metadata
        metadata_file = output_dir / "metadata.json"
        metadata_file.write_text(json.dumps(metadata.dict(), indent=2))
        
        logger.info(f"Successfully converted {len(tools)} tools to MCP server")
        return metadata

    def convert_single_tool(
        self,
        tool: MCPTool,
        output_dir: Union[str, Path],
        server_name: Optional[str] = None
    ) -> Path:
        """Convert a single tool to MCP server."""
        output_dir = Path(output_dir)
        
        if not server_name:
            server_name = f"{tool.name}-mcp-server"
        
        config = MCPConfig(
            server_name=server_name,
            server_version="1.0.0",
            description=f"MCP server for {tool.name}",
            author=tool.author or "MCPify",
            protocol="stdio",
            tools=[tool],
            observability=True,
        )
        
        return self.generator.generate_server(config, output_dir)

    def validate_tools(self, tools: List[MCPTool]) -> List[str]:
        """Validate discovered tools and return validation errors."""
        errors = []
        
        for tool in tools:
            # Check required fields
            if not tool.name:
                errors.append(f"Tool missing name: {tool}")
            
            if not tool.description:
                errors.append(f"Tool {tool.name} missing description")
            
            if not tool.input_schema:
                errors.append(f"Tool {tool.name} missing input schema")
            
            # Check input schema structure
            if "type" not in tool.input_schema:
                errors.append(f"Tool {tool.name} input schema missing type")
            
            if tool.input_schema.get("type") != "object":
                errors.append(f"Tool {tool.name} input schema must be object type")
            
            # Check for PII handling if required
            if (self.governance_policy and 
                self.governance_policy.require_pii_tags and 
                not tool.pii_handling):
                errors.append(f"Tool {tool.name} missing PII handling policy")
        
        return errors

    def generate_client_sdk(
        self,
        config: MCPConfig,
        output_dir: Union[str, Path],
        languages: List[str] = None
    ) -> None:
        """Generate client SDKs for multiple languages."""
        if languages is None:
            languages = ["python", "javascript", "typescript"]
        
        output_dir = Path(output_dir)
        sdk_dir = output_dir / "sdk"
        sdk_dir.mkdir(exist_ok=True)
        
        for language in languages:
            try:
                client_code = self.generator.generate_client_code(config, language)
                client_file = sdk_dir / f"client.{language}"
                client_file.write_text(client_code)
                logger.info(f"Generated {language} client SDK")
            except Exception as e:
                logger.error(f"Failed to generate {language} client SDK: {e}")

    def _detect_framework(self, tools: List[MCPTool]) -> str:
        """Detect the most common framework from tools."""
        if not tools:
            return "unknown"
        
        frameworks = [tool.framework for tool in tools if tool.framework]
        if not frameworks:
            return "custom"
        
        # Return the most common framework
        from collections import Counter
        return Counter(frameworks).most_common(1)[0][0]

    def export_tool_registry(
        self,
        tools: List[MCPTool],
        output_file: Union[str, Path]
    ) -> None:
        """Export tools to a registry format."""
        registry_data = {
            "version": "1.0.0",
            "generated_at": datetime.now().isoformat(),
            "tools": [tool.dict() for tool in tools],
            "total_tools": len(tools),
        }
        
        output_file = Path(output_file)
        output_file.write_text(json.dumps(registry_data, indent=2))
        
        logger.info(f"Exported {len(tools)} tools to registry: {output_file}")

    def import_tool_registry(
        self,
        registry_file: Union[str, Path]
    ) -> List[MCPTool]:
        """Import tools from a registry file."""
        registry_file = Path(registry_file)
        
        if not registry_file.exists():
            raise FileNotFoundError(f"Registry file not found: {registry_file}")
        
        with open(registry_file, 'r') as f:
            registry_data = json.load(f)
        
        tools = []
        for tool_data in registry_data.get("tools", []):
            try:
                tool = MCPTool(**tool_data)
                tools.append(tool)
            except Exception as e:
                logger.error(f"Failed to parse tool from registry: {e}")
        
        logger.info(f"Imported {len(tools)} tools from registry")
        return tools
