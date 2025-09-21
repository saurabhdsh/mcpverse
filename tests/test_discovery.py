"""Tests for tool discovery functionality."""

import pytest
from pathlib import Path
from mcpify.core.discovery import ToolDiscovery
from mcpify.core.schemas import GovernancePolicy


class TestToolDiscovery:
    """Test cases for ToolDiscovery class."""
    
    def test_init(self):
        """Test ToolDiscovery initialization."""
        discovery = ToolDiscovery()
        assert discovery.governance_policy is None
        
        policy = GovernancePolicy(allow_frameworks=["langgraph"])
        discovery_with_policy = ToolDiscovery(policy)
        assert discovery_with_policy.governance_policy == policy
    
    def test_detect_framework(self):
        """Test framework detection."""
        discovery = ToolDiscovery()
        
        # Test LangGraph decorators
        decorators = ["tool", "node"]
        assert discovery._detect_framework(decorators, "") == "langgraph"
        
        # Test CrewAI decorators
        decorators = ["agent", "task"]
        assert discovery._detect_framework(decorators, "") == "crewai"
        
        # Test custom framework
        decorators = ["custom_decorator"]
        assert discovery._detect_framework(decorators, "") == "custom"
    
    def test_is_tool_function(self):
        """Test tool function detection."""
        discovery = ToolDiscovery()
        
        # Test LangGraph tools
        assert discovery._is_tool_function(["tool"], "langgraph") == True
        assert discovery._is_tool_function(["node"], "langgraph") == True
        assert discovery._is_tool_function(["random"], "langgraph") == False
        
        # Test CrewAI tools
        assert discovery._is_tool_function(["agent"], "crewai") == True
        assert discovery._is_tool_function(["task"], "crewai") == True
        assert discovery._is_tool_function(["random"], "crewai") == False
        
        # Test custom tools
        assert discovery._is_tool_function(["tool"], "custom") == True
        assert discovery._is_tool_function(["mcp_tool"], "custom") == True
        assert discovery._is_tool_function(["random"], "custom") == False
    
    def test_extract_docstring(self):
        """Test docstring extraction."""
        discovery = ToolDiscovery()
        
        # Mock AST function node
        class MockFuncNode:
            def __init__(self, body):
                self.body = body
        
        class MockExpr:
            def __init__(self, value):
                self.value = value
        
        class MockConstant:
            def __init__(self, value):
                self.value = value
        
        # Test with docstring
        docstring_node = MockConstant("This is a docstring")
        expr_node = MockExpr(docstring_node)
        func_node = MockFuncNode([expr_node])
        
        result = discovery._extract_docstring(func_node)
        assert result == "This is a docstring"
        
        # Test without docstring
        func_node_no_doc = MockFuncNode([])
        result = discovery._extract_docstring(func_node_no_doc)
        assert result is None
    
    def test_extract_input_schema(self):
        """Test input schema extraction."""
        discovery = ToolDiscovery()
        
        # Mock AST function node
        class MockArg:
            def __init__(self, arg, annotation=None):
                self.arg = arg
                self.annotation = annotation
        
        class MockFuncNode:
            def __init__(self, args):
                self.args = args
        
        class MockArgs:
            def __init__(self, args, defaults):
                self.args = args
                self.defaults = defaults
        
        # Test function with parameters
        args = [
            MockArg("param1"),
            MockArg("param2"),
            MockArg("self")  # Should be skipped
        ]
        func_args = MockArgs(args, [])
        func_node = MockFuncNode(func_args)
        
        schema = discovery._extract_input_schema(func_node)
        
        assert schema["type"] == "object"
        assert "param1" in schema["properties"]
        assert "param2" in schema["properties"]
        assert "self" not in schema["properties"]
        assert "param1" in schema["required"]
        assert "param2" in schema["required"]
    
    def test_apply_governance_policy(self):
        """Test governance policy application."""
        policy = GovernancePolicy(
            allow_frameworks=["langgraph"],
            deny_frameworks=["crewai"],
            max_tools_per_project=2
        )
        discovery = ToolDiscovery(policy)
        
        # Mock tools
        from mcpify.core.schemas import MCPTool
        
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
            ),
            MCPTool(
                name="tool3",
                description="Test tool 3", 
                input_schema={"type": "object", "properties": {}},
                framework="langgraph"
            )
        ]
        
        filtered_tools = discovery._apply_governance_policy(tools)
        
        # Should only include langgraph tools and respect max limit
        assert len(filtered_tools) == 2
        assert all(tool.framework == "langgraph" for tool in filtered_tools)
        assert filtered_tools[0].name == "tool1"
        assert filtered_tools[1].name == "tool3"
