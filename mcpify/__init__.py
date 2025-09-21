"""MCPify - Universal MCP Converter with Interactive CLI."""

__version__ = "0.1.0"
__author__ = "MCPify Team"
__email__ = "team@mcpify.dev"

from mcpify.core.converter import MCPConverter
from mcpify.core.discovery import ToolDiscovery
from mcpify.core.generator import MCPGenerator
from mcpify.cli.app import app

__all__ = [
    "MCPConverter",
    "ToolDiscovery", 
    "MCPGenerator",
    "app",
]
