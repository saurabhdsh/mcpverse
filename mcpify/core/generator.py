"""MCP server generator for discovered tools."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import structlog
from jinja2 import Environment, FileSystemLoader

from mcpify.core.schemas import MCPConfig, MCPTool, MCPToolMetadata

logger = structlog.get_logger(__name__)


class MCPGenerator:
    """Generates MCP servers from discovered tools."""

    def __init__(self, templates_dir: Optional[Path] = None):
        """Initialize generator with templates directory."""
        self.templates_dir = templates_dir or Path(__file__).parent / "templates"
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.templates_dir)),
            autoescape=True
        )

    def generate_server(
        self, 
        config: MCPConfig, 
        output_dir: Path,
        metadata: Optional[MCPToolMetadata] = None
    ) -> Path:
        """Generate a complete MCP server from configuration."""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Generating MCP server in {output_dir}")
        
        # Generate main server file
        server_file = self._generate_server_file(config, output_dir)
        
        # Generate requirements file
        self._generate_requirements_file(output_dir)
        
        # Generate configuration files
        self._generate_config_files(config, output_dir)
        
        # Generate Docker files
        self._generate_docker_files(config, output_dir)
        
        # Generate README
        self._generate_readme(config, output_dir, metadata)
        
        # Generate tool schemas
        self._generate_tool_schemas(config, output_dir)
        
        logger.info(f"MCP server generated successfully in {output_dir}")
        return output_dir

    def _generate_server_file(self, config: MCPConfig, output_dir: Path) -> Path:
        """Generate the main MCP server Python file."""
        template = self.jinja_env.get_template("server.py.j2")
        
        server_content = template.render(
            config=config,
            tools=config.tools,
            protocol=config.protocol,
            host=config.host,
            port=config.port,
            observability=config.observability,
            logging_level=config.logging_level,
        )
        
        server_file = output_dir / "server.py"
        server_file.write_text(server_content)
        
        # Make executable
        server_file.chmod(0o755)
        
        return server_file

    def _generate_requirements_file(self, output_dir: Path) -> Path:
        """Generate requirements.txt file."""
        requirements = [
            "mcp>=1.0.0",
            "pydantic>=2.0.0",
            "structlog>=23.0.0",
            "httpx>=0.25.0",
        ]
        
        req_file = output_dir / "requirements.txt"
        req_file.write_text("\n".join(requirements) + "\n")
        
        return req_file

    def _generate_config_files(self, config: MCPConfig, output_dir: Path) -> Path:
        """Generate configuration files."""
        # Generate MCP configuration
        mcp_config = {
            "mcpServers": {
                config.server_name: {
                    "command": "python",
                    "args": ["server.py"],
                    "env": {
                        "MCP_SERVER_NAME": config.server_name,
                        "MCP_SERVER_VERSION": config.server_version,
                    }
                }
            }
        }
        
        config_file = output_dir / "mcp_config.json"
        config_file.write_text(json.dumps(mcp_config, indent=2))
        
        # Generate environment file
        env_content = f"""# MCP Server Configuration
MCP_SERVER_NAME={config.server_name}
MCP_SERVER_VERSION={config.server_version}
MCP_SERVER_DESCRIPTION={config.description}
MCP_SERVER_AUTHOR={config.author}
MCP_PROTOCOL={config.protocol}
MCP_HOST={config.host or 'localhost'}
MCP_PORT={config.port or 8000}
MCP_OBSERVABILITY={str(config.observability).lower()}
MCP_LOGGING_LEVEL={config.logging_level}
"""
        
        env_file = output_dir / ".env"
        env_file.write_text(env_content)
        
        return config_file

    def _generate_docker_files(self, config: MCPConfig, output_dir: Path) -> None:
        """Generate Docker configuration files."""
        # Generate Dockerfile
        dockerfile_content = f"""FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \\
    gcc \\
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create non-root user
RUN useradd -m -u 1000 mcpuser && chown -R mcpuser:mcpuser /app
USER mcpuser

# Expose port
EXPOSE {config.port or 8000}

# Run the server
CMD ["python", "server.py"]
"""
        
        dockerfile = output_dir / "Dockerfile"
        dockerfile.write_text(dockerfile_content)
        
        # Generate docker-compose.yml
        compose_content = f"""version: '3.8'

services:
  mcp-server:
    build: .
    ports:
      - "{config.port or 8000}:{config.port or 8000}"
    environment:
      - MCP_SERVER_NAME={config.server_name}
      - MCP_SERVER_VERSION={config.server_version}
      - MCP_PROTOCOL={config.protocol}
      - MCP_HOST=0.0.0.0
      - MCP_PORT={config.port or 8000}
    volumes:
      - ./logs:/app/logs
    restart: unless-stopped
"""
        
        compose_file = output_dir / "docker-compose.yml"
        compose_file.write_text(compose_content)

    def _generate_readme(
        self, 
        config: MCPConfig, 
        output_dir: Path, 
        metadata: Optional[MCPToolMetadata] = None
    ) -> Path:
        """Generate README.md for the MCP server."""
        template = self.jinja_env.get_template("README.md.j2")
        
        readme_content = template.render(
            config=config,
            tools=config.tools,
            metadata=metadata,
        )
        
        readme_file = output_dir / "README.md"
        readme_file.write_text(readme_content)
        
        return readme_file

    def _generate_tool_schemas(self, config: MCPConfig, output_dir: Path) -> Path:
        """Generate individual tool schema files."""
        schemas_dir = output_dir / "schemas"
        schemas_dir.mkdir(exist_ok=True)
        
        for tool in config.tools:
            schema_file = schemas_dir / f"{tool.name}.json"
            schema_data = {
                "name": tool.name,
                "description": tool.description,
                "input_schema": tool.input_schema,
                "output_schema": tool.output_schema,
                "metadata": {
                    "framework": tool.framework,
                    "version": tool.version,
                    "author": tool.author,
                    "tags": tool.tags,
                    "pii_handling": tool.pii_handling,
                }
            }
            
            schema_file.write_text(json.dumps(schema_data, indent=2))
        
        return schemas_dir

    def generate_tool_wrapper(self, tool: MCPTool) -> str:
        """Generate a wrapper function for a specific tool."""
        template = self.jinja_env.get_template("tool_wrapper.py.j2")
        
        return template.render(tool=tool)

    def generate_client_code(self, config: MCPConfig, language: str = "python") -> str:
        """Generate client code for consuming the MCP server."""
        template = self.jinja_env.get_template(f"client_{language}.j2")
        
        return template.render(config=config, tools=config.tools)
