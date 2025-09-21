"""FastAPI application for MCP tool registry."""

import json
from datetime import datetime
from typing import Dict, List, Optional
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Depends, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import structlog

from mcpify.registry.database import Database, get_database
from mcpify.registry.models import ToolRegistryEntry, ToolSearchRequest, ToolSearchResponse
from mcpify.registry.auth import get_current_user, require_permission
from mcpify.registry.analytics import AnalyticsService

logger = structlog.get_logger(__name__)


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="MCPify Registry",
        description="Registry service for MCP tools and servers",
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Initialize services
    analytics = AnalyticsService()
    
    @app.get("/")
    async def root():
        """Root endpoint with API information."""
        return {
            "name": "MCPify Registry",
            "version": "0.1.0",
            "description": "Registry service for MCP tools and servers",
            "docs": "/docs",
            "health": "/health"
        }
    
    @app.get("/health")
    async def health_check():
        """Health check endpoint."""
        return {"status": "healthy", "timestamp": datetime.now().isoformat()}
    
    @app.post("/tools", response_model=ToolRegistryEntry)
    async def publish_tool(
        tool_data: dict,
        current_user: str = Depends(get_current_user),
        db: Database = Depends(get_database)
    ):
        """Publish a new tool to the registry."""
        try:
            # Validate tool data
            tool_entry = ToolRegistryEntry(
                id=str(uuid4()),
                name=tool_data["name"],
                description=tool_data["description"],
                version=tool_data.get("version", "1.0.0"),
                author=current_user,
                framework=tool_data.get("framework", "custom"),
                tags=tool_data.get("tags", []),
                tool_schema=tool_data["tool_schema"],
                published_at=datetime.now().isoformat(),
                access_level=tool_data.get("access_level", "public"),
            )
            
            # Save to database
            await db.create_tool(tool_entry)
            
            # Track analytics
            analytics.track_tool_published(tool_entry.id, current_user)
            
            logger.info(f"Tool published: {tool_entry.name} by {current_user}")
            return tool_entry
            
        except Exception as e:
            logger.error(f"Failed to publish tool: {e}")
            raise HTTPException(status_code=400, detail=str(e))
    
    @app.get("/tools", response_model=ToolSearchResponse)
    async def search_tools(
        query: Optional[str] = Query(None, description="Search query"),
        framework: Optional[str] = Query(None, description="Filter by framework"),
        tags: Optional[str] = Query(None, description="Filter by tags (comma-separated)"),
        author: Optional[str] = Query(None, description="Filter by author"),
        limit: int = Query(20, ge=1, le=100, description="Number of results to return"),
        offset: int = Query(0, ge=0, description="Number of results to skip"),
        db: Database = Depends(get_database)
    ):
        """Search for tools in the registry."""
        try:
            # Parse tags
            tag_list = tags.split(",") if tags else []
            
            # Search tools
            tools, total = await db.search_tools(
                query=query,
                framework=framework,
                tags=tag_list,
                author=author,
                limit=limit,
                offset=offset
            )
            
            return ToolSearchResponse(
                tools=tools,
                total=total,
                limit=limit,
                offset=offset,
                has_more=(offset + limit) < total
            )
            
        except Exception as e:
            logger.error(f"Failed to search tools: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/tools/{tool_id}", response_model=ToolRegistryEntry)
    async def get_tool(
        tool_id: str,
        db: Database = Depends(get_database)
    ):
        """Get a specific tool by ID."""
        try:
            tool = await db.get_tool(tool_id)
            if not tool:
                raise HTTPException(status_code=404, detail="Tool not found")
            
            # Track view
            analytics.track_tool_viewed(tool_id)
            
            return tool
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to get tool {tool_id}: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.put("/tools/{tool_id}", response_model=ToolRegistryEntry)
    async def update_tool(
        tool_id: str,
        tool_data: dict,
        current_user: str = Depends(get_current_user),
        db: Database = Depends(get_database)
    ):
        """Update a tool (only by author or admin)."""
        try:
            # Check permissions
            existing_tool = await db.get_tool(tool_id)
            if not existing_tool:
                raise HTTPException(status_code=404, detail="Tool not found")
            
            if existing_tool.author != current_user:
                require_permission(current_user, "admin")
            
            # Update tool
            updated_tool = existing_tool.copy(update=tool_data)
            updated_tool.published_at = datetime.now().isoformat()
            
            await db.update_tool(tool_id, updated_tool)
            
            logger.info(f"Tool updated: {tool_id} by {current_user}")
            return updated_tool
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to update tool {tool_id}: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.delete("/tools/{tool_id}")
    async def delete_tool(
        tool_id: str,
        current_user: str = Depends(get_current_user),
        db: Database = Depends(get_database)
    ):
        """Delete a tool (only by author or admin)."""
        try:
            # Check permissions
            existing_tool = await db.get_tool(tool_id)
            if not existing_tool:
                raise HTTPException(status_code=404, detail="Tool not found")
            
            if existing_tool.author != current_user:
                require_permission(current_user, "admin")
            
            # Delete tool
            await db.delete_tool(tool_id)
            
            logger.info(f"Tool deleted: {tool_id} by {current_user}")
            return {"message": "Tool deleted successfully"}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to delete tool {tool_id}: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.post("/tools/{tool_id}/download")
    async def download_tool(
        tool_id: str,
        db: Database = Depends(get_database)
    ):
        """Download a tool (track analytics)."""
        try:
            tool = await db.get_tool(tool_id)
            if not tool:
                raise HTTPException(status_code=404, detail="Tool not found")
            
            # Track download
            analytics.track_tool_downloaded(tool_id)
            
            # Increment download count
            await db.increment_downloads(tool_id)
            
            return {"message": "Download tracked", "tool_id": tool_id}
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to track download for tool {tool_id}: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/analytics/tools/{tool_id}")
    async def get_tool_analytics(
        tool_id: str,
        current_user: str = Depends(get_current_user),
        db: Database = Depends(get_database)
    ):
        """Get analytics for a specific tool (author or admin only)."""
        try:
            # Check permissions
            tool = await db.get_tool(tool_id)
            if not tool:
                raise HTTPException(status_code=404, detail="Tool not found")
            
            if tool.author != current_user:
                require_permission(current_user, "admin")
            
            # Get analytics
            analytics_data = await analytics.get_tool_analytics(tool_id)
            
            return analytics_data
            
        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Failed to get analytics for tool {tool_id}: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/frameworks")
    async def get_frameworks(db: Database = Depends(get_database)):
        """Get list of supported frameworks."""
        try:
            frameworks = await db.get_frameworks()
            return {"frameworks": frameworks}
        except Exception as e:
            logger.error(f"Failed to get frameworks: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    @app.get("/tags")
    async def get_tags(db: Database = Depends(get_database)):
        """Get list of available tags."""
        try:
            tags = await db.get_tags()
            return {"tags": tags}
        except Exception as e:
            logger.error(f"Failed to get tags: {e}")
            raise HTTPException(status_code=500, detail=str(e))
    
    return app
