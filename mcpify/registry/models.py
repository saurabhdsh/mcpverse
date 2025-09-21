"""Pydantic models for the registry service."""

from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field

from mcpify.core.schemas import MCPTool


class ToolRegistryEntry(BaseModel):
    """Entry in the tool registry."""
    
    id: str = Field(..., description="Unique identifier for the tool")
    name: str = Field(..., description="Name of the tool")
    description: str = Field(..., description="Description of the tool")
    version: str = Field("1.0.0", description="Version of the tool")
    author: str = Field(..., description="Author of the tool")
    framework: str = Field(..., description="Source framework")
    tags: List[str] = Field(default_factory=list, description="Tags for categorization")
    tool_schema: MCPTool = Field(..., description="Full tool schema")
    published_at: str = Field(..., description="When the tool was published")
    updated_at: Optional[str] = Field(None, description="When the tool was last updated")
    downloads: int = Field(0, description="Number of downloads")
    rating: Optional[float] = Field(None, description="Average rating")
    is_verified: bool = Field(False, description="Whether the tool is verified")
    access_level: str = Field("public", description="Access level (public, private, restricted)")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")


class ToolSearchRequest(BaseModel):
    """Request model for tool search."""
    
    query: Optional[str] = Field(None, description="Search query")
    framework: Optional[str] = Field(None, description="Filter by framework")
    tags: List[str] = Field(default_factory=list, description="Filter by tags")
    author: Optional[str] = Field(None, description="Filter by author")
    limit: int = Field(20, ge=1, le=100, description="Number of results to return")
    offset: int = Field(0, ge=0, description="Number of results to skip")
    sort_by: str = Field("published_at", description="Field to sort by")
    sort_order: str = Field("desc", description="Sort order (asc, desc)")


class ToolSearchResponse(BaseModel):
    """Response model for tool search."""
    
    tools: List[ToolRegistryEntry] = Field(..., description="List of tools")
    total: int = Field(..., description="Total number of tools matching the query")
    limit: int = Field(..., description="Number of results returned")
    offset: int = Field(..., description="Number of results skipped")
    has_more: bool = Field(False, description="Whether there are more results")


class ToolAnalytics(BaseModel):
    """Analytics data for a tool."""
    
    tool_id: str = Field(..., description="Tool ID")
    views: int = Field(0, description="Number of views")
    downloads: int = Field(0, description="Number of downloads")
    unique_downloaders: int = Field(0, description="Number of unique downloaders")
    rating: Optional[float] = Field(None, description="Average rating")
    rating_count: int = Field(0, description="Number of ratings")
    last_viewed: Optional[str] = Field(None, description="Last view timestamp")
    last_downloaded: Optional[str] = Field(None, description="Last download timestamp")


class UserProfile(BaseModel):
    """User profile information."""
    
    username: str = Field(..., description="Username")
    email: str = Field(..., description="Email address")
    full_name: Optional[str] = Field(None, description="Full name")
    bio: Optional[str] = Field(None, description="User bio")
    avatar_url: Optional[str] = Field(None, description="Avatar URL")
    created_at: str = Field(..., description="Account creation timestamp")
    last_active: Optional[str] = Field(None, description="Last active timestamp")
    tools_published: int = Field(0, description="Number of tools published")
    total_downloads: int = Field(0, description="Total downloads of user's tools")


class ToolRating(BaseModel):
    """Tool rating and review."""
    
    tool_id: str = Field(..., description="Tool ID")
    user_id: str = Field(..., description="User ID")
    rating: int = Field(..., ge=1, le=5, description="Rating (1-5)")
    review: Optional[str] = Field(None, description="Review text")
    created_at: str = Field(..., description="Rating timestamp")
    updated_at: Optional[str] = Field(None, description="Last update timestamp")


class ToolRegistry(BaseModel):
    """Main registry model."""
    
    name: str = Field(..., description="Registry name")
    version: str = Field(..., description="Registry version")
    description: str = Field(..., description="Registry description")
    total_tools: int = Field(0, description="Total number of tools")
    total_downloads: int = Field(0, description="Total downloads")
    supported_frameworks: List[str] = Field(default_factory=list, description="Supported frameworks")
    created_at: str = Field(..., description="Registry creation timestamp")
    last_updated: str = Field(..., description="Last update timestamp")


class RegistryStats(BaseModel):
    """Registry statistics."""
    
    total_tools: int = Field(0, description="Total number of tools")
    total_downloads: int = Field(0, description="Total downloads")
    total_users: int = Field(0, description="Total number of users")
    tools_by_framework: Dict[str, int] = Field(default_factory=dict, description="Tools by framework")
    popular_tags: List[Dict[str, Any]] = Field(default_factory=list, description="Popular tags")
    recent_tools: List[ToolRegistryEntry] = Field(default_factory=list, description="Recently published tools")
    top_authors: List[Dict[str, Any]] = Field(default_factory=list, description="Top authors by downloads")


class APIKey(BaseModel):
    """API key for authentication."""
    
    key_id: str = Field(..., description="API key ID")
    user_id: str = Field(..., description="User ID")
    name: str = Field(..., description="API key name")
    permissions: List[str] = Field(default_factory=list, description="Permissions")
    created_at: str = Field(..., description="Creation timestamp")
    last_used: Optional[str] = Field(None, description="Last used timestamp")
    is_active: bool = Field(True, description="Whether the key is active")


class WebhookEvent(BaseModel):
    """Webhook event for tool updates."""
    
    event_type: str = Field(..., description="Type of event")
    tool_id: str = Field(..., description="Tool ID")
    tool_name: str = Field(..., description="Tool name")
    author: str = Field(..., description="Tool author")
    timestamp: str = Field(..., description="Event timestamp")
    data: Dict[str, Any] = Field(default_factory=dict, description="Event data")
