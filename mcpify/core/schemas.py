"""Pydantic schemas for MCP tools and metadata."""

from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


class MCPToolInput(BaseModel):
    """Input schema for an MCP tool."""
    
    name: str = Field(..., description="Name of the input parameter")
    type: str = Field(..., description="Type of the input parameter")
    description: Optional[str] = Field(None, description="Description of the input parameter")
    required: bool = Field(True, description="Whether this input is required")
    default: Optional[Any] = Field(None, description="Default value for the input")
    enum: Optional[List[str]] = Field(None, description="Allowed values for enum types")


class MCPToolOutput(BaseModel):
    """Output schema for an MCP tool."""
    
    type: str = Field(..., description="Type of the output")
    description: Optional[str] = Field(None, description="Description of the output")
    properties: Optional[Dict[str, Any]] = Field(None, description="Properties of complex output types")


class MCPTool(BaseModel):
    """MCP Tool definition."""
    
    name: str = Field(..., description="Name of the tool")
    description: str = Field(..., description="Description of what the tool does")
    input_schema: Dict[str, Any] = Field(..., description="JSON Schema for input parameters")
    output_schema: Optional[Dict[str, Any]] = Field(None, description="JSON Schema for output")
    source_file: Optional[str] = Field(None, description="Source file where tool is defined")
    source_function: Optional[str] = Field(None, description="Function name in source file")
    framework: Optional[str] = Field(None, description="Source framework (langgraph, crewai, etc.)")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    version: str = Field("1.0.0", description="Version of the tool")
    author: Optional[str] = Field(None, description="Author of the tool")
    pii_handling: Optional[str] = Field(None, description="PII handling policy")


class MCPToolMetadata(BaseModel):
    """Metadata for a collection of MCP tools."""
    
    project_name: str = Field(..., description="Name of the source project")
    project_version: str = Field("1.0.0", description="Version of the source project")
    framework: str = Field(..., description="Source framework")
    tools: List[MCPTool] = Field(..., description="List of discovered tools")
    generated_at: str = Field(..., description="Timestamp when tools were generated")
    mcpify_version: str = Field(..., description="Version of MCPify used")
    total_tools: int = Field(..., description="Total number of tools discovered")


class MCPRegistryEntry(BaseModel):
    """Entry in the MCP Registry."""
    
    id: str = Field(..., description="Unique identifier for the tool")
    name: str = Field(..., description="Name of the tool")
    description: str = Field(..., description="Description of the tool")
    version: str = Field(..., description="Version of the tool")
    author: str = Field(..., description="Author of the tool")
    framework: str = Field(..., description="Source framework")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    tool_schema: MCPTool = Field(..., description="Full tool schema")
    published_at: str = Field(..., description="When the tool was published")
    downloads: int = Field(0, description="Number of downloads")
    rating: Optional[float] = Field(None, description="Average rating")
    is_verified: bool = Field(False, description="Whether the tool is verified")
    access_level: str = Field("public", description="Access level (public, private, restricted)")


class GovernancePolicy(BaseModel):
    """Governance policy for tool discovery and generation."""
    
    allow_frameworks: List[str] = Field(default_factory=list, description="Allowed frameworks")
    deny_frameworks: List[str] = Field(default_factory=list, description="Denied frameworks")
    allow_patterns: List[str] = Field(default_factory=list, description="Allowed function patterns")
    deny_patterns: List[str] = Field(default_factory=list, description="Denied function patterns")
    require_pii_tags: bool = Field(False, description="Require PII handling tags")
    max_tools_per_project: Optional[int] = Field(None, description="Maximum tools per project")
    required_metadata: List[str] = Field(default_factory=list, description="Required metadata fields")


class MCPConfig(BaseModel):
    """Configuration for MCP server generation."""
    
    server_name: str = Field(..., description="Name of the MCP server")
    server_version: str = Field("1.0.0", description="Version of the MCP server")
    description: str = Field(..., description="Description of the MCP server")
    author: str = Field(..., description="Author of the MCP server")
    protocol: str = Field("stdio", description="Protocol to use (stdio, http)")
    host: Optional[str] = Field("localhost", description="Host for HTTP protocol")
    port: Optional[int] = Field(8000, description="Port for HTTP protocol")
    tools: List[MCPTool] = Field(..., description="Tools to include in the server")
    governance: Optional[GovernancePolicy] = Field(None, description="Governance policy")
    observability: bool = Field(True, description="Enable observability features")
    logging_level: str = Field("INFO", description="Logging level")
