"""Authentication and authorization for the registry service."""

from typing import Optional
from fastapi import HTTPException, Depends, Header
import structlog

logger = structlog.get_logger(__name__)


def get_current_user(authorization: Optional[str] = Header(None)) -> str:
    """Get current user from authorization header."""
    if not authorization:
        # For demo purposes, return a default user
        # In production, implement proper JWT or API key validation
        return "demo_user"
    
    # Simple API key validation (replace with proper implementation)
    if authorization.startswith("Bearer "):
        token = authorization[7:]
        # TODO: Validate JWT token
        return "authenticated_user"
    elif authorization.startswith("ApiKey "):
        api_key = authorization[7:]
        # TODO: Validate API key
        return "api_user"
    
    raise HTTPException(status_code=401, detail="Invalid authorization header")


def require_permission(user: str, permission: str) -> None:
    """Check if user has required permission."""
    # Simple permission check (replace with proper RBAC implementation)
    if permission == "admin":
        if user not in ["admin", "demo_user"]:  # demo_user has admin for demo
            raise HTTPException(status_code=403, detail="Insufficient permissions")
    elif permission == "write":
        if not user:
            raise HTTPException(status_code=403, detail="Authentication required")
    # Add more permission checks as needed


def get_user_permissions(user: str) -> list:
    """Get list of permissions for a user."""
    # Simple permission mapping (replace with proper RBAC implementation)
    if user == "admin":
        return ["read", "write", "admin"]
    elif user == "demo_user":
        return ["read", "write", "admin"]  # Demo user has all permissions
    elif user:
        return ["read", "write"]
    else:
        return ["read"]
