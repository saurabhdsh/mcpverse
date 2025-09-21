"""Tool discovery engine for various agentic frameworks."""

import ast
import inspect
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple, Union

import structlog
from pydantic import BaseModel

from mcpify.core.schemas import MCPTool, MCPToolInput, MCPToolOutput, GovernancePolicy

logger = structlog.get_logger(__name__)


class ToolDiscovery:
    """Discovers tools from various agentic frameworks."""

    def __init__(self, governance_policy: Optional[GovernancePolicy] = None):
        """Initialize tool discovery with optional governance policy."""
        self.governance_policy = governance_policy
        self.framework_patterns = {
            "langgraph": [
                r"@tool\s*\(",
                r"@node\s*\(",
                r"def\s+\w+.*tool",
            ],
            "crewai": [
                r"@agent\s*\(",
                r"@task\s*\(",
                r"@crew\s*\(",
            ],
            "autogen": [
                r"@agent\s*\(",
                r"@group_chat\s*\(",
                r"@user_proxy\s*\(",
            ],
            "openai_assistant": [
                r"@assistant_tool\s*\(",
                r"@function\s*\(",
            ],
            "semantic_kernel": [
                r"@kernel_function\s*\(",
                r"@sk_function\s*\(",
            ],
            "custom": [
                r"@tool\s*\(",
                r"@mcp_tool\s*\(",
                r"def\s+\w+.*tool",
            ],
        }

    def discover_tools(
        self, 
        source_path: Union[str, Path], 
        framework: Optional[str] = None
    ) -> List[MCPTool]:
        """Discover tools from source code."""
        source_path = Path(source_path)
        
        if not source_path.exists():
            raise FileNotFoundError(f"Source path does not exist: {source_path}")
        
        tools = []
        
        if source_path.is_file():
            tools.extend(self._discover_from_file(source_path, framework))
        else:
            tools.extend(self._discover_from_directory(source_path, framework))
        
        # Apply governance policy
        if self.governance_policy:
            tools = self._apply_governance_policy(tools)
        
        logger.info(f"Discovered {len(tools)} tools from {source_path}")
        return tools

    def _discover_from_file(self, file_path: Path, framework: Optional[str] = None) -> List[MCPTool]:
        """Discover tools from a single Python file."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            tree = ast.parse(content)
            tools = []
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    tool = self._extract_tool_from_function(node, file_path, content, framework)
                    if tool:
                        tools.append(tool)
                elif isinstance(node, ast.ClassDef):
                    class_tools = self._extract_tools_from_class(node, file_path, content, framework)
                    tools.extend(class_tools)
            
            return tools
            
        except Exception as e:
            logger.error(f"Error discovering tools from {file_path}: {e}")
            return []

    def _discover_from_directory(self, dir_path: Path, framework: Optional[str] = None) -> List[MCPTool]:
        """Discover tools from a directory of Python files."""
        tools = []
        
        for py_file in dir_path.rglob("*.py"):
            if py_file.name.startswith("__"):
                continue
            
            file_tools = self._discover_from_file(py_file, framework)
            tools.extend(file_tools)
        
        return tools

    def _extract_tool_from_function(
        self, 
        func_node: ast.FunctionDef, 
        file_path: Path, 
        content: str,
        framework: Optional[str] = None
    ) -> Optional[MCPTool]:
        """Extract tool information from a function definition."""
        # Check if function has tool decorators
        decorators = [self._get_decorator_name(dec) for dec in func_node.decorator_list]
        
        # Determine framework if not specified
        if not framework:
            framework = self._detect_framework(decorators, content)
        
        if not self._is_tool_function(decorators, framework):
            return None
        
        # Extract tool metadata
        name = func_node.name
        description = self._extract_docstring(func_node)
        
        # Extract input schema
        input_schema = self._extract_input_schema(func_node)
        
        # Extract output schema
        output_schema = self._extract_output_schema(func_node)
        
        # Extract tags and metadata
        tags = self._extract_tags(func_node, content)
        pii_handling = self._extract_pii_handling(func_node, content)
        
        return MCPTool(
            name=name,
            description=description or f"Tool: {name}",
            input_schema=input_schema,
            output_schema=output_schema,
            source_file=str(file_path),
            source_function=name,
            framework=framework,
            tags=tags,
            pii_handling=pii_handling,
        )

    def _extract_tools_from_class(
        self, 
        class_node: ast.ClassDef, 
        file_path: Path, 
        content: str,
        framework: Optional[str] = None
    ) -> List[MCPTool]:
        """Extract tools from a class definition."""
        tools = []
        
        for node in class_node.body:
            if isinstance(node, ast.FunctionDef):
                tool = self._extract_tool_from_function(node, file_path, content, framework)
                if tool:
                    tool.name = f"{class_node.name}.{tool.name}"
                    tools.append(tool)
        
        return tools

    def _get_decorator_name(self, decorator: ast.expr) -> str:
        """Get the name of a decorator."""
        if isinstance(decorator, ast.Name):
            return decorator.id
        elif isinstance(decorator, ast.Attribute):
            return decorator.attr
        elif isinstance(decorator, ast.Call):
            if isinstance(decorator.func, ast.Name):
                return decorator.func.id
            elif isinstance(decorator.func, ast.Attribute):
                return decorator.func.attr
        return ""

    def _detect_framework(self, decorators: List[str], content: str) -> str:
        """Detect the framework based on decorators and content."""
        for framework, patterns in self.framework_patterns.items():
            for pattern in patterns:
                if any(re.search(pattern, decorator, re.IGNORECASE) for decorator in decorators):
                    return framework
                if re.search(pattern, content, re.IGNORECASE):
                    return framework
        
        return "custom"

    def _is_tool_function(self, decorators: List[str], framework: str) -> bool:
        """Check if a function is a tool based on decorators and framework."""
        tool_decorators = {
            "langgraph": ["tool", "node"],
            "crewai": ["agent", "task"],
            "autogen": ["agent", "user_proxy"],
            "openai_assistant": ["assistant_tool", "function"],
            "semantic_kernel": ["kernel_function", "sk_function"],
            "custom": ["tool", "mcp_tool"],
        }
        
        framework_decorators = tool_decorators.get(framework, ["tool"])
        return any(dec.lower() in framework_decorators for dec in decorators)

    def _extract_docstring(self, func_node: ast.FunctionDef) -> Optional[str]:
        """Extract docstring from function."""
        if (func_node.body and 
            isinstance(func_node.body[0], ast.Expr) and 
            isinstance(func_node.body[0].value, ast.Constant) and
            isinstance(func_node.body[0].value.value, str)):
            return func_node.body[0].value.value.strip()
        return None

    def _extract_input_schema(self, func_node: ast.FunctionDef) -> Dict[str, Any]:
        """Extract input schema from function parameters."""
        schema = {
            "type": "object",
            "properties": {},
            "required": []
        }
        
        for arg in func_node.args.args:
            if arg.arg == "self":
                continue
                
            param_name = arg.arg
            param_type = self._get_annotation_type(arg.annotation)
            
            schema["properties"][param_name] = {
                "type": param_type,
                "description": f"Parameter: {param_name}"
            }
            
            # Check if parameter has default value
            has_default = len(func_node.args.defaults) > 0 and len(func_node.args.args) - len(func_node.args.defaults) <= func_node.args.args.index(arg)
            
            if not has_default:
                schema["required"].append(param_name)
        
        return schema

    def _extract_output_schema(self, func_node: ast.FunctionDef) -> Optional[Dict[str, Any]]:
        """Extract output schema from function return annotation."""
        if func_node.returns:
            return_type = self._get_annotation_type(func_node.returns)
            return {
                "type": return_type,
                "description": f"Return value of type {return_type}"
            }
        return None

    def _get_annotation_type(self, annotation: Optional[ast.expr]) -> str:
        """Convert AST annotation to string type."""
        if annotation is None:
            return "any"
        
        if isinstance(annotation, ast.Name):
            return annotation.id
        elif isinstance(annotation, ast.Constant):
            return str(annotation.value)
        elif isinstance(annotation, ast.Str):  # Python < 3.8
            return annotation.s
        else:
            return "any"

    def _extract_tags(self, func_node: ast.FunctionDef, content: str) -> List[str]:
        """Extract tags from function or surrounding content."""
        tags = []
        
        # Look for @tags decorator or similar
        for decorator in func_node.decorator_list:
            if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Name):
                if decorator.func.id.lower() in ["tags", "tag"]:
                    for arg in decorator.args:
                        if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                            tags.append(arg.value)
        
        return tags

    def _extract_pii_handling(self, func_node: ast.FunctionDef, content: str) -> Optional[str]:
        """Extract PII handling policy from function."""
        # Look for @pii decorator or similar
        for decorator in func_node.decorator_list:
            if isinstance(decorator, ast.Call) and isinstance(decorator.func, ast.Name):
                if decorator.func.id.lower() in ["pii", "pii_handling"]:
                    for arg in decorator.args:
                        if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                            return arg.value
        
        return None

    def _apply_governance_policy(self, tools: List[MCPTool]) -> List[MCPTool]:
        """Apply governance policy to filter tools."""
        if not self.governance_policy:
            return tools
        
        filtered_tools = []
        
        for tool in tools:
            # Check framework allow/deny lists
            if (self.governance_policy.allow_frameworks and 
                tool.framework not in self.governance_policy.allow_frameworks):
                continue
            
            if (self.governance_policy.deny_frameworks and 
                tool.framework in self.governance_policy.deny_frameworks):
                continue
            
            # Check pattern allow/deny lists
            if (self.governance_policy.allow_patterns and 
                not any(re.search(pattern, tool.name, re.IGNORECASE) 
                       for pattern in self.governance_policy.allow_patterns)):
                continue
            
            if (self.governance_policy.deny_patterns and 
                any(re.search(pattern, tool.name, re.IGNORECASE) 
                    for pattern in self.governance_policy.deny_patterns)):
                continue
            
            # Check PII requirements
            if (self.governance_policy.require_pii_tags and 
                not tool.pii_handling):
                continue
            
            # Check max tools limit
            if (self.governance_policy.max_tools_per_project and 
                len(filtered_tools) >= self.governance_policy.max_tools_per_project):
                break
            
            filtered_tools.append(tool)
        
        return filtered_tools
