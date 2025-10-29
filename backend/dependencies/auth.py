from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import get_db
from services.auth_service import AuthService
from schemas.siwe import UserClaims
from typing import Dict, Any

# HTTP Bearer token scheme
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Get the current authenticated user from JWT token."""
    try:
        auth_service = AuthService(db)
        claims = auth_service.verify_token(credentials.credentials)
        
        return {
            "id": int(claims.sub),
            "eth_address": claims.eth_address,
            "roles": claims.roles,
            "iat": claims.iat,
            "exp": claims.exp
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )


def get_current_user_optional(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> Dict[str, Any] | None:
    """Get the current authenticated user from JWT token, returns None if not authenticated."""
    try:
        return get_current_user(credentials, db)
    except HTTPException:
        return None


def require_roles(required_roles: list):
    """Dependency factory for role-based access control."""
    def role_checker(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
        user_roles = current_user.get("roles", [])
        
        if not any(role in user_roles for role in required_roles):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Required roles: {required_roles}. User roles: {user_roles}"
            )
        
        return current_user
    
    return role_checker


def require_voter(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Require user to be a voter."""
    return require_roles(["voter"])(current_user)


def require_org_admin(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Require user to be an organization admin."""
    return require_roles(["org_admin"])(current_user)


def require_admin(current_user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """Require user to be a system admin."""
    return require_roles(["admin", "super_admin"])(current_user)

