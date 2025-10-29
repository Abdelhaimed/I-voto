import os
from jose import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from models.voter import Voter
from models.organization import Organization
from models.user import User, UserType
from schemas.siwe import UserClaims
from services.user_management_service import UserManagementService


class AuthService:
    """Service for JWT authentication and user management."""
    
    def __init__(self, db: Session):
        self.db = db
        self.secret_key = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
        self.algorithm = "HS256"
        self.access_token_expire_minutes = int(os.getenv("JWT_EXPIRE_MINUTES", "30"))

    def create_access_token(self, eth_address: str, user_id: Optional[str] = None) -> str:
        """Create a JWT access token for the authenticated user."""
        now = datetime.now(timezone.utc)
        expire = now + timedelta(minutes=self.access_token_expire_minutes)
        
        # Get or create user from database
        user = self.get_or_create_user(eth_address)
        
        payload = {
            "sub": str(user.id),  # user_id
            "eth_address": eth_address,
            "roles": self.get_user_roles(user),
            "iat": now,
            "exp": expire
        }
        
        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        return token

    def verify_token(self, token: str) -> UserClaims:
        """Verify and decode a JWT token."""
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            
            # Validate required fields
            if "sub" not in payload or "eth_address" not in payload:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                                  detail="Invalid token payload")
            
            return UserClaims(**payload)
            
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                              detail="Token has expired")
        except jwt.JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                              detail="Invalid token")

    def get_or_create_user(self, eth_address: str) -> User:
        """Get or find user based on Ethereum address."""
        # Look up user by their Ethereum address via UserAddress
        from models.user_address import UserAddress
        
        user_address = self.db.query(UserAddress).filter_by(
            eth_address=eth_address,
            is_active=True
        ).first()
        
        if user_address and user_address.user:
            return user_address.user
        
        # If no user found, raise an error
        # Voters must be registered by an admin before they can sign in
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No registered voter found with address {eth_address}. Please contact an administrator to be added as a voter."
        )

    def get_user_roles(self, user: User) -> list:
        """Get user roles based on their database record."""
        # Return roles based on user type
        if user.user_type == UserType.VOTER:
            return ["voter"]
        elif user.user_type == UserType.ORG_ADMIN:
            return ["org_admin"]
        elif user.user_type == UserType.SUPER_ADMIN:
            return ["super_admin"]
        elif user.user_type == UserType.CANDIDATE:
            return ["candidate"]
        else:
            return []

    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return self.db.query(User).filter_by(id=user_id).first()

    def get_user_by_eth_address(self, eth_address: str) -> Optional[User]:
        """Get user by Ethereum address."""
        from models.user_address import UserAddress
        user_address = self.db.query(UserAddress).filter_by(
            eth_address=eth_address,
            is_active=True
        ).first()
        return user_address.user if user_address else None

    def refresh_token(self, token: str) -> str:
        """Refresh an existing token."""
        claims = self.verify_token(token)
        return self.create_access_token(claims.eth_address, claims.sub)

    def revoke_token(self, token: str) -> bool:
        """Revoke a token (in a real implementation, you'd add it to a blacklist)."""
        # For now, we'll just verify the token is valid
        # In production, you'd want to maintain a token blacklist
        try:
            self.verify_token(token)
            return True
        except:
            return False

    def login(self, request) -> Dict[str, Any]:
        """Login with email and password (legacy method)."""
        from services.dual_auth_service import DualAuthService
        dual_auth = DualAuthService(self.db)
        return dual_auth.login_with_password(request.email, request.password)

    def register(self, request) -> Dict[str, Any]:
        """Register a new user (legacy method)."""
        from services.dual_auth_service import DualAuthService
        dual_auth = DualAuthService(self.db)
        return dual_auth.register_user(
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