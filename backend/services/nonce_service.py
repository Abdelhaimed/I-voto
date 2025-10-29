import secrets
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.nonce import Nonce
from datetime import datetime, timedelta, timezone
from typing import Optional


class NonceService:
    """Service for managing SIWE nonces."""
    
    def __init__(self, db: Session):
        self.db = db
        self.nonce_expiry_minutes = 120  # Nonces expire in 2 hours (for testing)

    def generate_nonce(self) -> str:
        """Generate a cryptographically secure nonce."""
        return secrets.token_urlsafe(32)

    def create_nonce(self) -> Nonce:
        """Create a new nonce and store it in the database."""
        nonce_value = self.generate_nonce()
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=self.nonce_expiry_minutes)
        
        nonce = Nonce(
            nonce=nonce_value,
            expires_at=expires_at,
            used=False
        )
        
        self.db.add(nonce)
        self.db.commit()
        self.db.refresh(nonce)
        
        return nonce

    def validate_nonce(self, nonce_value: str) -> bool:
        """Validate a nonce - check if it exists, is not used, and not expired."""
        nonce = self.db.query(Nonce).filter_by(nonce=nonce_value).first()
        
        if not nonce:
            return False
        
        if nonce.used:
            return False
        
        if nonce.expires_at < datetime.now(timezone.utc):
            return False
        
        return True

    def use_nonce(self, nonce_value: str) -> bool:
        """Mark a nonce as used."""
        nonce = self.db.query(Nonce).filter_by(nonce=nonce_value).first()
        
        if not nonce:
            return False
        
        if nonce.used:
            return False
        
        if nonce.expires_at < datetime.now(timezone.utc):
            return False
        
        nonce.used = True
        nonce.used_at = datetime.now(timezone.utc)
        self.db.commit()
        
        return True

    def cleanup_expired_nonces(self) -> int:
        """Clean up expired nonces from the database."""
        expired_count = self.db.query(Nonce).filter(
            Nonce.expires_at < datetime.now(timezone.utc)
        ).delete()
        
        self.db.commit()
        return expired_count

    def get_nonce(self, nonce_value: str) -> Optional[Nonce]:
        """Get a nonce by value."""
        return self.db.query(Nonce).filter_by(nonce=nonce_value).first()
