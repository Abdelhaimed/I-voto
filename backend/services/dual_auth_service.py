#!/usr/bin/env python3
"""
Dual Authentication Service
Supports both MetaMask (SIWE) and traditional username/password authentication
"""
import os
import hashlib
from jose import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional, Dict, Any, Union
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from passlib.context import CryptContext

from models.user import User
from models.voter import Voter
from models.user_address import UserAddress, AddressType
from schemas.siwe import UserClaims
from services.user_management_service import UserManagementService

# Password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class DualAuthService:
    """Unified authentication service supporting both SIWE and traditional auth."""
    
    def __init__(self, db: Session):
        self.db = db
        self.secret_key = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
        self.algorithm = "HS256"
        self.access_token_expire_minutes = int(os.getenv("JWT_EXPIRE_MINUTES", "30"))
        self.user_mgmt = UserManagementService(db)

    # ==================== JWT TOKEN MANAGEMENT ====================
    
    def create_access_token(self, user_id: int, auth_method: str, eth_address: Optional[str] = None) -> str:
        """Create a JWT access token for the authenticated user."""
        now = datetime.now(timezone.utc)
        expire = now + timedelta(minutes=self.access_token_expire_minutes)
        
        # Get user roles
        roles = self.user_mgmt.get_user_roles_by_id(user_id)
        
        payload = {
            "sub": str(user_id),  # user_id
            "auth_method": auth_method,  # "siwe" or "password"
            "eth_address": eth_address,  # Only for SIWE auth
            "roles": roles,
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
            if "sub" not in payload or "auth_method" not in payload:
                raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                                  detail="Invalid token payload")
            
            return UserClaims(**payload)
            
        except jwt.ExpiredSignatureError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                              detail="Token has expired")
        except jwt.JWTError:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, 
                              detail="Invalid token")

    # ==================== TRADITIONAL AUTHENTICATION ====================
    
    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """Authenticate user with email and password."""
        user = self.db.query(User).filter(User.email == email).first()
        if not user:
            return None
        
        if not self.verify_password(password, user.hashed_password):
            return None
        
        return user

    def verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """Verify a password against its hash."""
        # Truncate password to 72 bytes for bcrypt compatibility
        if len(plain_password.encode('utf-8')) > 72:
            plain_password = plain_password[:72]
        return pwd_context.verify(plain_password, hashed_password)

    def get_password_hash(self, password: str) -> str:
        """Hash a password."""
        # Truncate password to 72 bytes for bcrypt compatibility
        if len(password.encode('utf-8')) > 72:
            password = password[:72]
        return pwd_context.hash(password)

    def create_user_with_password(self, email: str, password: str, user_type: str, **kwargs) -> User:
        """Create a new user with password authentication."""
        # Check if user already exists
        existing_user = self.db.query(User).filter(User.email == email).first()
        if existing_user:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
        
        # Filter kwargs to only include valid User model fields
        valid_user_fields = {'is_active'}
        user_kwargs = {k: v for k, v in kwargs.items() if k in valid_user_fields}
        
        # Create new user
        user = User(
            email=email,
            hashed_password=self.get_password_hash(password),
            user_type=user_type,
            **user_kwargs
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        return user

    # ==================== SIWE AUTHENTICATION ====================
    
    def get_or_create_user_by_eth_address(self, eth_address: str) -> User:
        """Get or create a user based on Ethereum address."""
        # First, try to find an existing user with this address
        user_address = self.db.query(UserAddress).filter(
            UserAddress.eth_address == eth_address,
            UserAddress.is_active == True
        ).first()
        
        if user_address:
            return user_address.user
        
        # Create a new user with the eth_address as email (temporary)
        # In a real system, you might want to require additional registration
        temp_email = f"{eth_address}@metamask.local"
        
        user = User(
            email=temp_email,
            user_type="voter",  # Default type for SIWE users
            is_active=True
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        # Create user address record
        user_address = UserAddress(
            user_id=user.id,
            eth_address=eth_address,
            address_type=AddressType.PRIMARY,
            is_active=True
        )
        
        self.db.add(user_address)
        self.db.commit()
        
        return user

    def link_eth_address_to_user(self, user_id: int, eth_address: str, address_type: AddressType = AddressType.PRIMARY) -> UserAddress:
        """Link an Ethereum address to an existing user."""
        # Check if address is already linked
        existing = self.db.query(UserAddress).filter(
            UserAddress.eth_address == eth_address,
            UserAddress.is_active == True
        ).first()
        
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Address already linked to another user"
            )
        
        # Create new user address
        user_address = UserAddress(
            user_id=user_id,
            eth_address=eth_address,
            address_type=address_type,
            is_active=True
        )
        
        self.db.add(user_address)
        self.db.commit()
        self.db.refresh(user_address)
        
        return user_address

    # ==================== UNIFIED USER MANAGEMENT ====================
    
    def get_user_by_id(self, user_id: int) -> Optional[User]:
        """Get user by ID."""
        return self.db.query(User).filter(User.id == user_id).first()

    def get_user_by_email(self, email: str) -> Optional[User]:
        """Get user by email."""
        return self.db.query(User).filter(User.email == email).first()

    def get_user_by_eth_address(self, eth_address: str) -> Optional[User]:
        """Get user by Ethereum address."""
        user_address = self.db.query(UserAddress).filter(
            UserAddress.eth_address == eth_address,
            UserAddress.is_active == True
        ).first()
        
        return user_address.user if user_address else None

    def get_user_roles(self, user: User) -> list:
        """Get user roles based on their database record."""
        return self.user_mgmt.get_user_roles_by_id(user.id)

    def get_user_addresses(self, user: User) -> list:
        """Get all active addresses for a user."""
        return self.db.query(UserAddress).filter(
            UserAddress.user_id == user.id,
            UserAddress.is_active == True
        ).all()

    # ==================== AUTHENTICATION METHODS ====================
    
    def login_with_password(self, email: str, password: str) -> Dict[str, Any]:
        """Login with email and password."""
        user = self.authenticate_user(email, password)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Incorrect email or password"
            )
        
        # Create token
        token = self.create_access_token(user.id, "password")
        
        return {
            "access_token": token,
            "token_type": "bearer",
            "user_id": user.id,
            "email": user.email,
            "user_type": user.user_type
        }

    def login_with_siwe(self, eth_address: str) -> Dict[str, Any]:
        """Login with SIWE (MetaMask)."""
        user = self.get_or_create_user_by_eth_address(eth_address)
        
        # Create token
        token = self.create_access_token(user.id, "siwe", eth_address)
        
        return {
            "access_token": token,
            "token_type": "bearer",
            "user_id": user.id,
            "email": user.email,
            "user_type": user.user_type
        }

    def refresh_token(self, token: str) -> str:
        """Refresh an existing token."""
        claims = self.verify_token(token)
        user = self.get_user_by_id(int(claims.sub))
        if not user:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="User not found"
            )
        
        return self.create_access_token(
            user.id, 
            claims.auth_method, 
            claims.eth_address
        )

    def revoke_token(self, token: str) -> bool:
        """Revoke a token (in a real implementation, you'd add it to a blacklist)."""
        try:
            self.verify_token(token)
            return True
        except:
            return False

    # ==================== USER REGISTRATION ====================
    
    def register_user(self, email: str, password: str, user_type: str, **kwargs) -> Dict[str, Any]:
        """Register a new user with password authentication."""
        user = self.create_user_with_password(email, password, user_type, **kwargs)
        
        # Create token for immediate login
        token = self.create_access_token(user.id, "password")
        
        return {
            "access_token": token,
            "token_type": "bearer",
            "user_id": user.id,
            "email": user.email,
            "user_type": user.user_type
        }

    def link_metamask_to_user(self, user_id: int, eth_address: str) -> Dict[str, Any]:
        """Link a MetaMask address to an existing user."""
        user = self.get_user_by_id(user_id)
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found"
            )
        
        # Link the address
        user_address = self.link_eth_address_to_user(user_id, eth_address)
        
        return {
            "message": "MetaMask address linked successfully",
            "user": {
                "id": user.id,
                "email": user.email,
                "user_type": user.user_type,
                "roles": self.get_user_roles(user),
                "addresses": [addr.eth_address for addr in self.get_user_addresses(user)]
            }
        }
