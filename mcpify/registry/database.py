"""Database layer for the registry service."""

import json
from datetime import datetime
from typing import Dict, List, Optional, Tuple
from pathlib import Path

import structlog
from pydantic import BaseModel

from mcpify.registry.models import ToolRegistryEntry, ToolSearchRequest

logger = structlog.get_logger(__name__)


class Database:
    """Simple file-based database for the registry."""
    
    def __init__(self, data_dir: Path = Path("./data")):
        """Initialize database with data directory."""
        self.data_dir = data_dir
        self.data_dir.mkdir(exist_ok=True)
        
        self.tools_file = self.data_dir / "tools.json"
        self.analytics_file = self.data_dir / "analytics.json"
        
        # Initialize files if they don't exist
        if not self.tools_file.exists():
            self.tools_file.write_text("[]")
        
        if not self.analytics_file.exists():
            self.analytics_file.write_text("{}")
    
    async def create_tool(self, tool: ToolRegistryEntry) -> ToolRegistryEntry:
        """Create a new tool in the database."""
        tools = self._load_tools()
        
        # Check if tool already exists
        for existing_tool in tools:
            if existing_tool["name"] == tool.name and existing_tool["author"] == tool.author:
                raise ValueError(f"Tool '{tool.name}' by {tool.author} already exists")
        
        # Add new tool
        tool_dict = tool.dict()
        tools.append(tool_dict)
        
        self._save_tools(tools)
        
        logger.info(f"Created tool: {tool.name} by {tool.author}")
        return tool
    
    async def get_tool(self, tool_id: str) -> Optional[ToolRegistryEntry]:
        """Get a tool by ID."""
        tools = self._load_tools()
        
        for tool_dict in tools:
            if tool_dict["id"] == tool_id:
                return ToolRegistryEntry(**tool_dict)
        
        return None
    
    async def update_tool(self, tool_id: str, tool: ToolRegistryEntry) -> ToolRegistryEntry:
        """Update a tool in the database."""
        tools = self._load_tools()
        
        for i, tool_dict in enumerate(tools):
            if tool_dict["id"] == tool_id:
                tools[i] = tool.dict()
                self._save_tools(tools)
                
                logger.info(f"Updated tool: {tool_id}")
                return tool
        
        raise ValueError(f"Tool {tool_id} not found")
    
    async def delete_tool(self, tool_id: str) -> None:
        """Delete a tool from the database."""
        tools = self._load_tools()
        
        for i, tool_dict in enumerate(tools):
            if tool_dict["id"] == tool_id:
                del tools[i]
                self._save_tools(tools)
                
                logger.info(f"Deleted tool: {tool_id}")
                return
        
        raise ValueError(f"Tool {tool_id} not found")
    
    async def search_tools(
        self,
        query: Optional[str] = None,
        framework: Optional[str] = None,
        tags: Optional[List[str]] = None,
        author: Optional[str] = None,
        limit: int = 20,
        offset: int = 0
    ) -> Tuple[List[ToolRegistryEntry], int]:
        """Search for tools with filters."""
        tools = self._load_tools()
        filtered_tools = []
        
        for tool_dict in tools:
            tool = ToolRegistryEntry(**tool_dict)
            
            # Apply filters
            if query and query.lower() not in tool.name.lower() and query.lower() not in tool.description.lower():
                continue
            
            if framework and tool.framework != framework:
                continue
            
            if tags and not any(tag in tool.tags for tag in tags):
                continue
            
            if author and tool.author != author:
                continue
            
            filtered_tools.append(tool)
        
        # Apply pagination
        total = len(filtered_tools)
        paginated_tools = filtered_tools[offset:offset + limit]
        
        return paginated_tools, total
    
    async def increment_downloads(self, tool_id: str) -> None:
        """Increment download count for a tool."""
        tools = self._load_tools()
        
        for tool_dict in tools:
            if tool_dict["id"] == tool_id:
                tool_dict["downloads"] = tool_dict.get("downloads", 0) + 1
                self._save_tools(tools)
                return
        
        raise ValueError(f"Tool {tool_id} not found")
    
    async def get_frameworks(self) -> List[str]:
        """Get list of all frameworks in the database."""
        tools = self._load_tools()
        frameworks = set()
        
        for tool_dict in tools:
            framework = tool_dict.get("framework")
            if framework:
                frameworks.add(framework)
        
        return sorted(list(frameworks))
    
    async def get_tags(self) -> List[str]:
        """Get list of all tags in the database."""
        tools = self._load_tools()
        tags = set()
        
        for tool_dict in tools:
            tool_tags = tool_dict.get("tags", [])
            tags.update(tool_tags)
        
        return sorted(list(tags))
    
    async def get_tool_analytics(self, tool_id: str) -> Dict:
        """Get analytics data for a tool."""
        analytics = self._load_analytics()
        return analytics.get(tool_id, {})
    
    async def track_event(self, tool_id: str, event_type: str, data: Dict = None) -> None:
        """Track an analytics event."""
        analytics = self._load_analytics()
        
        if tool_id not in analytics:
            analytics[tool_id] = {
                "views": 0,
                "downloads": 0,
                "events": []
            }
        
        event = {
            "type": event_type,
            "timestamp": datetime.now().isoformat(),
            "data": data or {}
        }
        
        analytics[tool_id]["events"].append(event)
        
        # Update counters
        if event_type == "view":
            analytics[tool_id]["views"] += 1
        elif event_type == "download":
            analytics[tool_id]["downloads"] += 1
        
        self._save_analytics(analytics)
    
    def _load_tools(self) -> List[Dict]:
        """Load tools from file."""
        try:
            with open(self.tools_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load tools: {e}")
            return []
    
    def _save_tools(self, tools: List[Dict]) -> None:
        """Save tools to file."""
        try:
            with open(self.tools_file, 'w') as f:
                json.dump(tools, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save tools: {e}")
            raise
    
    def _load_analytics(self) -> Dict:
        """Load analytics from file."""
        try:
            with open(self.analytics_file, 'r') as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load analytics: {e}")
            return {}
    
    def _save_analytics(self, analytics: Dict) -> None:
        """Save analytics to file."""
        try:
            with open(self.analytics_file, 'w') as f:
                json.dump(analytics, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to save analytics: {e}")
            raise


# Dependency for FastAPI
_database_instance: Optional[Database] = None


def get_database() -> Database:
    """Get database instance (dependency for FastAPI)."""
    global _database_instance
    if _database_instance is None:
        _database_instance = Database()
    return _database_instance
