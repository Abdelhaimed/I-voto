from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class NonceRequest(BaseModel):
    """Request to get a nonce for SIWE authentication."""
    pass


class NonceResponse(BaseModel):
    """Response containing the nonce for SIWE authentication."""
    nonce: str
    expires_at: datetime


class SIWEMessage(BaseModel):
    """SIWE message structure (EIP-4361)."""
    domain: str
    address: str
    statement: str
    uri: str
    version: str = "1"
    chain_id: int
    nonce: str
    issued_at: str
    expiration_time: Optional[str] = None
    not_before: Optional[str] = None
    request_id: Optional[str] = None
    resources: Optional[list] = None


class SIWEVerifyRequest(BaseModel):
    """Request to verify SIWE signature."""
    message: str
    signature: str
    address: str


class SIWEVerifyResponse(BaseModel):
    """Response after successful SIWE verification."""
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: dict


class UserClaims(BaseModel):
    """JWT claims for authenticated user."""
    sub: str  # user_id
    auth_method: str
    eth_address: Optional[str] = None
    roles: list = []
    iat: int
    exp: int


class AuthError(BaseModel):
    """Authentication error response."""
    error: str
    error_description: Optional[str] = None
