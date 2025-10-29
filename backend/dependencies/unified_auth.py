#!/usr/bin/env python3
"""
Unified Authentication Dependencies
Supports both MetaMask (SIWE) and traditional username/password authentication
"""
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from typing import Dict, Any, Optional

from database import get_db
from services.dual_auth_service import DualAuthService
from schemas.siwe import UserClaims

# OAuth2 scheme for JWT tokens
security = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """
    Get current authenticated user from JWT token.
    Works with both SIWE and traditional authentication.
    """
    token = credentials.credentials
    
    try:
        auth_service = DualAuthService(db)
        claims = auth_service.verify_token(token)
        user = auth_service.get_user_by_id(int(claims.sub))
        
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        return {
            "id": user.id,
            "email": user.email,
            "user_type": user.user_type,
            "eth_address": claims.eth_address,
            "roles": claims.roles,
            "auth_method": claims.auth_method
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Authentication failed: {str(e)}"
        )


async def get_current_user_optional(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
    db: Session = Depends(get_db)
) -> Optional[Dict[str, Any]]:
    """
    Get current authenticated user from JWT token (optional).
    Returns None if not authenticated instead of raising an exception.
    """
    if not credentials:
        return None
    
    try:
        return await get_current_user(credentials, db)
    except HTTPException:
        return None


def require_roles(required_roles: list):
    """
    Dependency factory to require specific roles.
    
    Usage:
        @app.get("/admin-only")
        def admin_endpoint(user: dict = Depends(require_roles(["super_admin", "org_admin"]))):
            return {"message": "Admin access granted"}
    """
    def role_checker(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        user_roles = user.get("roles", [])
        
        # Check if user has any of the required roles
        if not any(role in user_roles for role in required_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {required_roles}"
            )
        
        return user
    
    return role_checker


def require_super_admin(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Require super admin role."""
    return require_roles(["super_admin"])(user)


def require_org_admin(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Require organization admin role."""
    return require_roles(["super_admin", "org_admin"])(user)


def require_voter(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Require voter role."""
    return require_roles(["super_admin", "org_admin", "voter"])(user)


def require_candidate(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Require candidate role."""
    return require_roles(["super_admin", "org_admin", "candidate"])(user)


def require_siwe_auth(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Require SIWE (MetaMask) authentication."""
    if user.get("auth_method") != "siwe":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This endpoint requires MetaMask authentication"
        )
    
    if not user.get("eth_address"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No Ethereum address found for SIWE user"
        )
    
    return user


def require_password_auth(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Require traditional password authentication."""
    if user.get("auth_method") != "password":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="This endpoint requires password authentication"
        )
    
    return user


def require_any_auth(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Require any authentication method (SIWE or password)."""
    return user


# ==================== ORGANIZATION-SPECIFIC AUTH ====================

def require_org_member(organization_id: int):
    """
    Dependency factory to require membership in a specific organization.
    
    Usage:
        @app.get("/org/{org_id}/admin")
        def org_admin_endpoint(
            org_id: int,
            user: dict = Depends(require_org_member(org_id))
        ):
            return {"message": "Organization access granted"}
    """
    def org_checker(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        # Super admins can access any organization
        if "super_admin" in user.get("roles", []):
            return user
        
        # Check if user is org admin for this organization
        # This would need to be implemented based on your organization structure
        # For now, we'll just check if they have org_admin role
        if "org_admin" in user.get("roles", []):
            return user
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied. Not a member of organization {organization_id}"
        )
    
    return org_checker


# ==================== ELECTION-SPECIFIC AUTH ====================

def require_election_participant(election_id: int):
    """
    Dependency factory to require participation in a specific election.
    
    Usage:
        @app.get("/election/{election_id}/vote")
        def vote_endpoint(
            election_id: int,
            user: dict = Depends(require_election_participant(election_id))
        ):
            return {"message": "Election access granted"}
    """
    def election_checker(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        # Super admins can access any election
        if "super_admin" in user.get("roles", []):
            return user
        
        # Check if user is eligible to participate in this election
        # This would need to be implemented based on your election structure
        # For now, we'll just check if they have voter role
        if "voter" in user.get("roles", []):
            return user
        
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied. Not eligible for election {election_id}"
        )
    
    return election_checker
