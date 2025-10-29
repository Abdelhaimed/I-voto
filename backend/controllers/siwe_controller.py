from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from services.nonce_service import NonceService
from services.siwe_service import SIWEService
from services.auth_service import AuthService
from dependencies.auth import get_current_user
from schemas.siwe import (
    NonceRequest,
    NonceResponse,
    SIWEVerifyRequest,
    SIWEVerifyResponse,
    AuthError
)
from typing import Dict, Any


router = APIRouter(prefix="/siwe", tags=["SIWE Authentication"])


@router.get(
    "/nonce",
    response_model=NonceResponse,
    description="Get a nonce for SIWE authentication.",
    responses={
        200: {
            "description": "Nonce generated successfully",
            "content": {
                "application/json": {
                    "example": {
                        "nonce": "abc123def456...",
                        "expires_at": "2024-01-01T12:00:00Z"
                    }
                }
            }
        }
    }
)
def get_nonce(db: Session = Depends(get_db)):
    """Get a nonce for SIWE authentication."""
    nonce_service = NonceService(db)
    nonce = nonce_service.create_nonce()
    
    return NonceResponse(
        nonce=nonce.nonce,
        expires_at=nonce.expires_at
    )


@router.post(
    "/verify",
    response_model=SIWEVerifyResponse,
    description="Verify SIWE signature and issue JWT token.",
    responses={
        200: {
            "description": "Authentication successful",
            "content": {
                "application/json": {
                    "example": {
                        "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                        "token_type": "bearer",
                        "expires_in": 1800,
                        "user": {
                            "id": 1,
                            "eth_address": "0x742d35Cc6634C0532925a3b8D4C9db96C4b4d8b6",
                            "roles": ["voter"]
                        }
                    }
                }
            }
        },
        400: {
            "description": "Invalid signature or message",
            "content": {
                "application/json": {
                    "example": {
                        "error": "invalid_signature",
                        "error_description": "The provided signature is invalid"
                    }
                }
            }
        }
    }
)
def verify_siwe(
    payload: SIWEVerifyRequest,
    db: Session = Depends(get_db)
):
    """Verify SIWE signature and issue JWT token."""
    try:
        nonce_service = NonceService(db)
        siwe_service = SIWEService(nonce_service)
        auth_service = AuthService(db)
        
        # Verify the SIWE message and signature
        verified_data = siwe_service.verify_siwe_message(
            message=payload.message,
            signature=payload.signature,
            address=payload.address
        )
        
        # Create JWT token
        access_token = auth_service.create_access_token(payload.address)
        
        # Get user information
        user = auth_service.get_user_by_eth_address(payload.address)
        
        return SIWEVerifyResponse(
            access_token=access_token,
            token_type="bearer",
            expires_in=1800,  # 30 minutes
            user={
                "id": user.id if user else None,
                "eth_address": payload.address,
                "roles": auth_service.get_user_roles(user) if user else ["voter"]
            }
        )
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Authentication failed: {str(e)}"
        )


@router.post(
    "/refresh",
    response_model=Dict[str, str],
    description="Refresh an existing JWT token.",
    responses={
        200: {
            "description": "Token refreshed successfully",
            "content": {
                "application/json": {
                    "example": {
                        "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                        "token_type": "bearer"
                    }
                }
            }
        },
        401: {
            "description": "Invalid or expired token",
            "content": {
                "application/json": {
                    "example": {
                        "error": "invalid_token",
                        "error_description": "The provided token is invalid or expired"
                    }
                }
            }
        }
    }
)
def refresh_token(
    token: str,
    db: Session = Depends(get_db)
):
    """Refresh an existing JWT token."""
    try:
        auth_service = AuthService(db)
        new_token = auth_service.refresh_token(token)
        
        return {
            "access_token": new_token,
            "token_type": "bearer"
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Token refresh failed: {str(e)}"
        )


@router.post(
    "/logout",
    response_model=Dict[str, str],
    description="Logout and revoke JWT token.",
    responses={
        200: {
            "description": "Logout successful",
            "content": {
                "application/json": {
                    "example": {
                        "message": "Successfully logged out"
                    }
                }
            }
        }
    }
)
def logout(
    token: str,
    db: Session = Depends(get_db)
):
    """Logout and revoke JWT token."""
    try:
        auth_service = AuthService(db)
        auth_service.revoke_token(token)
        
        return {"message": "Successfully logged out"}
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Logout failed: {str(e)}"
        )


@router.get(
    "/me",
    response_model=Dict[str, Any],
    description="Get current user information.",
    responses={
        200: {
            "description": "User information retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "eth_address": "0x742d35Cc6634C0532925a3b8D4C9db96C4b4d8b6",
                        "roles": ["voter"],
                        "elections": []
                    }
                }
            }
        },
        401: {
            "description": "Unauthorized",
            "content": {
                "application/json": {
                    "example": {
                        "error": "unauthorized",
                        "error_description": "Authentication required"
                    }
                }
            }
        }
    }
)
def get_current_user_info(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get current user information."""
    auth_service = AuthService(db)
    user = auth_service.get_user_by_eth_address(current_user["eth_address"])
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )
    
    return {
        "id": user.id,
        "eth_address": user.eth_address,
        "roles": current_user.get("roles", []),
        "elections": []  # You can populate this with user's elections
    }
