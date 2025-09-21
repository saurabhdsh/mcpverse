"""Analytics service for tracking tool usage and metrics."""

from datetime import datetime, timedelta
from typing import Dict, List, Optional
import structlog

from mcpify.registry.database import Database

logger = structlog.get_logger(__name__)


class AnalyticsService:
    """Service for tracking and analyzing tool usage."""
    
    def __init__(self, db: Optional[Database] = None):
        """Initialize analytics service."""
        self.db = db or Database()
    
    async def track_tool_published(self, tool_id: str, author: str) -> None:
        """Track when a tool is published."""
        await self.db.track_event(tool_id, "published", {"author": author})
        logger.info(f"Tracked tool publication: {tool_id} by {author}")
    
    async def track_tool_viewed(self, tool_id: str, user_id: Optional[str] = None) -> None:
        """Track when a tool is viewed."""
        await self.db.track_event(tool_id, "view", {"user_id": user_id})
        logger.debug(f"Tracked tool view: {tool_id}")
    
    async def track_tool_downloaded(self, tool_id: str, user_id: Optional[str] = None) -> None:
        """Track when a tool is downloaded."""
        await self.db.track_event(tool_id, "download", {"user_id": user_id})
        logger.info(f"Tracked tool download: {tool_id}")
    
    async def track_tool_rated(self, tool_id: str, rating: int, user_id: str) -> None:
        """Track when a tool is rated."""
        await self.db.track_event(tool_id, "rating", {
            "user_id": user_id,
            "rating": rating
        })
        logger.info(f"Tracked tool rating: {tool_id} - {rating} stars by {user_id}")
    
    async def get_tool_analytics(self, tool_id: str) -> Dict:
        """Get analytics data for a specific tool."""
        try:
            analytics_data = await self.db.get_tool_analytics(tool_id)
            
            # Calculate additional metrics
            events = analytics_data.get("events", [])
            
            # Count unique users
            unique_users = set()
            for event in events:
                user_id = event.get("data", {}).get("user_id")
                if user_id:
                    unique_users.add(user_id)
            
            # Calculate time-based metrics
            now = datetime.now()
            last_24h = now - timedelta(days=1)
            last_7d = now - timedelta(days=7)
            last_30d = now - timedelta(days=30)
            
            recent_events = [
                e for e in events 
                if datetime.fromisoformat(e["timestamp"]) > last_24h
            ]
            
            weekly_events = [
                e for e in events 
                if datetime.fromisoformat(e["timestamp"]) > last_7d
            ]
            
            monthly_events = [
                e for e in events 
                if datetime.fromisoformat(e["timestamp"]) > last_30d
            ]
            
            # Calculate average rating
            ratings = [
                e["data"]["rating"] for e in events 
                if e["type"] == "rating" and "rating" in e["data"]
            ]
            avg_rating = sum(ratings) / len(ratings) if ratings else None
            
            return {
                "tool_id": tool_id,
                "total_views": analytics_data.get("views", 0),
                "total_downloads": analytics_data.get("downloads", 0),
                "unique_users": len(unique_users),
                "views_24h": len([e for e in recent_events if e["type"] == "view"]),
                "downloads_24h": len([e for e in recent_events if e["type"] == "download"]),
                "views_7d": len([e for e in weekly_events if e["type"] == "view"]),
                "downloads_7d": len([e for e in weekly_events if e["type"] == "download"]),
                "views_30d": len([e for e in monthly_events if e["type"] == "view"]),
                "downloads_30d": len([e for e in monthly_events if e["type"] == "download"]),
                "average_rating": avg_rating,
                "rating_count": len(ratings),
                "last_viewed": self._get_last_event_time(events, "view"),
                "last_downloaded": self._get_last_event_time(events, "download"),
                "events": events[-10:]  # Last 10 events
            }
            
        except Exception as e:
            logger.error(f"Failed to get analytics for tool {tool_id}: {e}")
            return {}
    
    async def get_registry_stats(self) -> Dict:
        """Get overall registry statistics."""
        try:
            # Get all tools
            tools, total_tools = await self.db.search_tools(limit=1000)
            
            # Calculate stats
            total_downloads = sum(tool.downloads for tool in tools)
            
            # Group by framework
            frameworks = {}
            for tool in tools:
                framework = tool.framework
                frameworks[framework] = frameworks.get(framework, 0) + 1
            
            # Get popular tags
            all_tags = {}
            for tool in tools:
                for tag in tool.tags:
                    all_tags[tag] = all_tags.get(tag, 0) + 1
            
            popular_tags = [
                {"tag": tag, "count": count}
                for tag, count in sorted(all_tags.items(), key=lambda x: x[1], reverse=True)[:10]
            ]
            
            # Get top authors
            authors = {}
            for tool in tools:
                author = tool.author
                if author not in authors:
                    authors[author] = {"tools": 0, "downloads": 0}
                authors[author]["tools"] += 1
                authors[author]["downloads"] += tool.downloads
            
            top_authors = [
                {"author": author, "tools": data["tools"], "downloads": data["downloads"]}
                for author, data in sorted(authors.items(), key=lambda x: x[1]["downloads"], reverse=True)[:10]
            ]
            
            return {
                "total_tools": total_tools,
                "total_downloads": total_downloads,
                "tools_by_framework": frameworks,
                "popular_tags": popular_tags,
                "top_authors": top_authors,
                "recent_tools": tools[:5]  # Most recent 5 tools
            }
            
        except Exception as e:
            logger.error(f"Failed to get registry stats: {e}")
            return {}
    
    def _get_last_event_time(self, events: List[Dict], event_type: str) -> Optional[str]:
        """Get the timestamp of the last event of a specific type."""
        matching_events = [e for e in events if e["type"] == event_type]
        if matching_events:
            return max(matching_events, key=lambda x: x["timestamp"])["timestamp"]
        return None
