#!/usr/bin/env python3
"""
Unified Authentication Controller
Handles both MetaMask (SIWE) and traditional username/password authentication
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any

from database import get_db
from services.dual_auth_service import DualAuthService
from services.nonce_service import NonceService
from services.siwe_service import SIWEService
from schemas.siwe import NonceRequest, NonceResponse, SIWEVerifyRequest
from schemas.auth import LoginRequest, RegisterRequest, AuthResponse

router = APIRouter(prefix="/auth", tags=["Unified Authentication"])


# ==================== TRADITIONAL AUTHENTICATION ====================

@router.post(
    "/login",
    response_model=AuthResponse,
    description="Login with email and password",
    responses={
        200: {
            "description": "Login successful",
            "content": {
                "application/json": {
                    "example": {
                        "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                        "token_type": "bearer",
                        "expires_in": 1800,
                        "user": {
                            "id": 1,
                            "email": "user@example.com",
                            "user_type": "voter",
                            "roles": ["voter"],
                            "addresses": []
                        }
                    }
                }
            }
        },
        401: {"description": "Incorrect email or password"}
    }
)
def login_with_password(
    request: LoginRequest,
    db: Session = Depends(get_db)
):
    """Login with email and password."""
    auth_service = DualAuthService(db)
    return auth_service.login_with_password(request.email, request.password)


@router.post(
    "/register",
    response_model=AuthResponse,
    description="Register a new user with email and password",
    responses={
        201: {
            "description": "Registration successful",
            "content": {
                "application/json": {
                    "example": {
                        "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                        "token_type": "bearer",
                        "expires_in": 1800,
                        "user": {
                            "id": 1,
                            "email": "user@example.com",
                            "user_type": "voter",
                            "roles": ["voter"],
                            "addresses": []
                        }
                    }
                }
            }
        },
        400: {"description": "Email already registered or invalid data"}
    }
)
def register_user(
    request: RegisterRequest,
    db: Session = Depends(get_db)
):
    """Register a new user with email and password."""
    auth_service = DualAuthService(db)
    return auth_service.register_user(
        email=request.email,
        password=request.password,
        user_type=request.user_type,
        first_name=getattr(request, 'first_name', None),
        last_name=getattr(request, 'last_name', None),
        document_id=getattr(request, 'document_id', None),
        organization_id=getattr(request, 'organization_id', None),
        phone_number=getattr(request, 'phone_number', None),
        address=getattr(request, 'address', None)
    )


# ==================== SIWE AUTHENTICATION ====================

@router.get(
    "/siwe/nonce",
    response_model=NonceResponse,
    description="Get a nonce for SIWE authentication",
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
def get_siwe_nonce(db: Session = Depends(get_db)):
    """Get a nonce for SIWE authentication."""
    nonce_service = NonceService(db)
    nonce = nonce_service.create_nonce()
    
    return NonceResponse(
        nonce=nonce.nonce,
        expires_at=nonce.expires_at
    )


@router.post(
    "/siwe/verify",
    response_model=AuthResponse,
    description="Verify SIWE signature and issue JWT token",
    responses={
        200: {
            "description": "SIWE authentication successful",
            "content": {
                "application/json": {
                    "example": {
                        "access_token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
                        "token_type": "bearer",
                        "expires_in": 1800,
                        "user": {
                            "id": 1,
                            "eth_address": "0x742d35Cc6634C0532925a3b8D4C9db96C4b4d8b6",
                            "user_type": "voter",
                            "roles": ["voter"],
                            "addresses": ["0x742d35Cc6634C0532925a3b8D4C9db96C4b4d8b6"]
                        }
                    }
                }
            }
        },
        400: {"description": "Invalid signature or message"}
    }
)
def verify_siwe(
    payload: SIWEVerifyRequest,
    db: Session = Depends(get_db)
):
    """Verify SIWE signature and issue JWT token."""
    try:
        print(f"DEBUG: Received payload - Address: {payload.address}")
        print(f"DEBUG: Received payload - Signature: {payload.signature}")
        print(f"DEBUG: Received payload - Message: {payload.message[:100]}...")
        
        nonce_service = NonceService(db)
        siwe_service = SIWEService(nonce_service)
        auth_service = DualAuthService(db)
        
        # Verify the SIWE message and signature
        verified_data = siwe_service.verify_siwe_message(
            message=payload.message,
            signature=payload.signature,
            address=payload.address
        )
        
        # Login with SIWE
        return auth_service.login_with_siwe(payload.address)
        
    except HTTPException as e:
        raise e
    except Exception as e:
        import traceback
        print(f"ERROR in SIWE verification: {str(e)}")
        print(f"Traceback: {traceback.format_exc()}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"SIWE authentication failed: {str(e)}"
        )


# ==================== META MASK LINKING ====================

@router.post(
    "/link-metamask",
    response_model=Dict[str, Any],
    description="Link a MetaMask address to an existing user account",
    responses={
        200: {
            "description": "MetaMask address linked successfully",
            "content": {
                "application/json": {
                    "example": {
                        "message": "MetaMask address linked successfully",
                        "user": {
                            "id": 1,
                            "email": "user@example.com",
                            "user_type": "voter",
                            "roles": ["voter"],
                            "addresses": ["0x742d35Cc6634C0532925a3b8D4C9db96C4b4d8b6"]
                        }
                    }
                }
            }
        },
        400: {"description": "Address already linked to another user"},
        404: {"description": "User not found"}
    }
)
def link_metamask_to_user(
    user_id: int,
    eth_address: str,
    db: Session = Depends(get_db)
):
    """Link a MetaMask address to an existing user account."""
    auth_service = DualAuthService(db)
    return auth_service.link_metamask_to_user(user_id, eth_address)


# ==================== TOKEN MANAGEMENT ====================

@router.post(
    "/refresh",
    response_model=Dict[str, str],
    description="Refresh an existing JWT token",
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
        401: {"description": "Invalid or expired token"}
    }
)
def refresh_token(
    token: str,
    db: Session = Depends(get_db)
):
    """Refresh an existing JWT token."""
    try:
        auth_service = DualAuthService(db)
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
    description="Logout and revoke JWT token",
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
    auth_service = DualAuthService(db)
    success = auth_service.revoke_token(token)
    
    if success:
        return {"message": "Successfully logged out"}
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid token"
        )


# ==================== USER INFO ====================

@router.get(
    "/me",
    response_model=Dict[str, Any],
    description="Get current user information",
    responses={
        200: {
            "description": "User information retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "email": "user@example.com",
                        "user_type": "voter",
                        "roles": ["voter"],
                        "addresses": ["0x742d35Cc6634C0532925a3b8D4C9db96C4b4d8b6"],
                        "auth_method": "password"
                    }
                }
            }
        },
        401: {"description": "Not authenticated"}
    }
)
def get_current_user_info(
    token: str,
    db: Session = Depends(get_db)
):
    """Get current user information."""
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
            "roles": claims.roles,
            "addresses": [addr.eth_address for addr in auth_service.get_user_addresses(user)],
            "auth_method": claims.auth_method
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get user info: {str(e)}"
        )
