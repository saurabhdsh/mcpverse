"""Tests for MCP converter functionality."""

import pytest
import tempfile
from pathlib import Path
from mcpify.core.converter import MCPConverter
from mcpify.core.schemas import MCPTool, GovernancePolicy


class TestMCPConverter:
    """Test cases for MCPConverter class."""
    
    def test_init(self):
        """Test MCPConverter initialization."""
        converter = MCPConverter()
        assert converter.discovery is not None
        assert converter.generator is not None
        assert converter.governance_policy is None
        
        policy = GovernancePolicy(allow_frameworks=["langgraph"])
        converter_with_policy = MCPConverter(policy)
        assert converter_with_policy.governance_policy == policy
    
    def test_validate_tools(self):
        """Test tool validation."""
        converter = MCPConverter()
        
        # Valid tools
        valid_tools = [
            MCPTool(
                name="tool1",
                description="Test tool 1",
                input_schema={"type": "object", "properties": {}}
            ),
            MCPTool(
                name="tool2",
                description="Test tool 2", 
                input_schema={"type": "object", "properties": {}}
            )
        ]
        
        errors = converter.validate_tools(valid_tools)
        assert len(errors) == 0
        
        # Invalid tools
        invalid_tools = [
            MCPTool(
                name="",  # Missing name
                description="Test tool",
                input_schema={"type": "object", "properties": {}}
            ),
            MCPTool(
                name="tool2",
                description="",  # Missing description
                input_schema={"type": "object", "properties": {}}
            ),
            MCPTool(
                name="tool3",
                description="Test tool",
                input_schema={"properties": {}}  # Missing type
            )
        ]
        
        errors = converter.validate_tools(invalid_tools)
        assert len(errors) > 0
        assert any("missing name" in error for error in errors)
        assert any("missing description" in error for error in errors)
        assert any("missing type" in error for error in errors)
    
    def test_validate_tools_with_governance(self):
        """Test tool validation with governance policy."""
        policy = GovernancePolicy(require_pii_tags=True)
        converter = MCPConverter(policy)
        
        # Tool without PII handling
        tool_without_pii = MCPTool(
            name="tool1",
            description="Test tool",
            input_schema={"type": "object", "properties": {}}
        )
        
        errors = converter.validate_tools([tool_without_pii])
        assert any("missing PII handling policy" in error for error in errors)
        
        # Tool with PII handling
        tool_with_pii = MCPTool(
            name="tool2",
            description="Test tool",
            input_schema={"type": "object", "properties": {}},
            pii_handling="anonymize"
        )
        
        errors = converter.validate_tools([tool_with_pii])
        assert not any("missing PII handling policy" in error for error in errors)
    
    def test_detect_framework(self):
        """Test framework detection from tools."""
        converter = MCPConverter()
        
        # Single framework
        tools = [
            MCPTool(
                name="tool1",
                description="Test tool",
                input_schema={"type": "object", "properties": {}},
                framework="langgraph"
            )
        ]
        
        framework = converter._detect_framework(tools)
        assert framework == "langgraph"
        
        # Multiple frameworks
        tools = [
            MCPTool(
                name="tool1",
                description="Test tool",
                input_schema={"type": "object", "properties": {}},
                framework="langgraph"
            ),
            MCPTool(
                name="tool2",
                description="Test tool",
                input_schema={"type": "object", "properties": {}},
                framework="langgraph"
            ),
            MCPTool(
                name="tool3",
                description="Test tool",
                input_schema={"type": "object", "properties": {}},
                framework="crewai"
            )
        ]
        
        framework = converter._detect_framework(tools)
        assert framework == "langgraph"  # Most common
        
        # No frameworks
        tools = [
            MCPTool(
                name="tool1",
                description="Test tool",
                input_schema={"type": "object", "properties": {}}
            )
        ]
        
        framework = converter._detect_framework(tools)
        assert framework == "unknown"
    
    def test_convert_single_tool(self, tmp_path):
        """Test converting a single tool."""
        converter = MCPConverter()
        
        tool = MCPTool(
            name="test_tool",
            description="Test tool for conversion",
            input_schema={"type": "object", "properties": {}},
            framework="custom"
        )
        
        output_dir = tmp_path / "mcp_server"
        result = converter.convert_single_tool(tool, output_dir)
        
        assert result.exists()
        assert (result / "server.py").exists()
        assert (result / "requirements.txt").exists()
        assert (result / "README.md").exists()
    
    def test_export_tool_registry(self, tmp_path):
        """Test exporting tools to registry format."""
        converter = MCPConverter()
        
        tools = [
            MCPTool(
                name="tool1",
                description="Test tool 1",
                input_schema={"type": "object", "properties": {}},
                framework="langgraph"
            ),
            MCPTool(
                name="tool2",
                description="Test tool 2",
                input_schema={"type": "object", "properties": {}},
                framework="crewai"
            )
        ]
        
        output_file = tmp_path / "registry.json"
        converter.export_tool_registry(tools, output_file)
        
        assert output_file.exists()
        
        # Verify content
        import json
        with open(output_file, 'r') as f:
            data = json.load(f)
        
        assert data["total_tools"] == 2
        assert len(data["tools"]) == 2
        assert data["tools"][0]["name"] == "tool1"
        assert data["tools"][1]["name"] == "tool2"
    
    def test_import_tool_registry(self, tmp_path):
        """Test importing tools from registry format."""
        converter = MCPConverter()
        
        # Create test registry file
        registry_data = {
            "version": "1.0.0",
            "generated_at": "2024-01-01T00:00:00",
            "tools": [
                {
                    "name": "tool1",
                    "description": "Test tool 1",
                    "input_schema": {"type": "object", "properties": {}},
                    "framework": "langgraph",
                    "version": "1.0.0"
                },
                {
                    "name": "tool2",
                    "description": "Test tool 2",
                    "input_schema": {"type": "object", "properties": {}},
                    "framework": "crewai",
                    "version": "1.0.0"
                }
            ],
            "total_tools": 2
        }
        
        registry_file = tmp_path / "registry.json"
        import json
        with open(registry_file, 'w') as f:
            json.dump(registry_data, f)
        
        # Import tools
        tools = converter.import_tool_registry(registry_file)
        
        assert len(tools) == 2
        assert tools[0].name == "tool1"
        assert tools[1].name == "tool2"
        assert tools[0].framework == "langgraph"
        assert tools[1].framework == "crewai"
