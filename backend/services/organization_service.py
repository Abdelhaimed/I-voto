from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
from fastapi import HTTPException, status
import logging

from schemas.organization import OrganizationCreate, OrganizationUpdate
from models.organization import Organization
from models.user import UserType

class OrganizationService:
    def __init__(self, db: Session):
        self.db = db

    def validate_super_admin(self, user) -> None:
        """Validate if user is a super admin."""
        if not user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Authentication required"
            )
        
        # Check if user has super admin role or user_type
        user_type = user.get("user_type") if isinstance(user, dict) else getattr(user, "user_type", None)
        roles = user.get("roles", []) if isinstance(user, dict) else getattr(user, "roles", [])
        
        if user_type != UserType.SUPER_ADMIN and "super_admin" not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only super administrators can perform this action"
            )

    def validate_org_access(self, user, organization_id: int) -> None:
        """Validate if user has access to organization (super admin or org admin of this org)."""
        if not user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Authentication required"
            )
        
        # Check if user is super admin
        user_type = user.get("user_type") if isinstance(user, dict) else getattr(user, "user_type", None)
        roles = user.get("roles", []) if isinstance(user, dict) else getattr(user, "roles", [])
        
        if user_type == UserType.SUPER_ADMIN or "super_admin" in roles:
            return
            
        # For org admin, we'd need to check organization access
        # For now, allow super admin only
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to this organization"
        )

    def create_organization(self, user, organization: OrganizationCreate) -> Organization:
        """Create a new organization. Only super admin can do this."""
        try:
            self.validate_super_admin(user)
            db_organization = Organization(
                name=organization.name,
                org_address=organization.org_address,
                description=organization.description,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            self.db.add(db_organization)
            self.db.commit()
            self.db.refresh(db_organization)
            return db_organization
        except Exception as e:
            logging.error(f"Error in OrganizationService.create_organization: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Internal server error: {e}")

    def get_organization(self, user, organization_id: int) -> Optional[Organization]:
        """Get an organization by ID. Super admin or org admin of this org can do this."""
        try:
            self.validate_org_access(user, organization_id)
            return self.db.query(Organization).filter(Organization.id == organization_id).first()
        except Exception as e:
            logging.error(f"Error in OrganizationService.get_organization: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Internal server error: {e}")

    def get_organizations(self, user, skip: int = 0, limit: int = 10) -> List[Organization]:
        """Get all organizations with pagination. Only super admin can do this."""
        self.validate_super_admin(user)
        try:
            return self.db.query(Organization).offset(skip).limit(limit).all()
        except Exception as e:
            logging.error(f"Error in OrganizationService.get_organizations: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Internal server error: {e}")

    def update_organization(self, user, organization_id: int, organization: OrganizationUpdate) -> Optional[Organization]:
        """Update an organization. Only super admin can do this."""
        try:
            self.validate_super_admin(user)
            db_organization = self.get_organization(user, organization_id)
            if not db_organization:
                return None
            update_data = organization.dict(exclude_unset=True)
            for field, value in update_data.items():
                setattr(db_organization, field, value)
            db_organization.updated_at = datetime.utcnow()
            self.db.commit()
            self.db.refresh(db_organization)
            return db_organization
        except Exception as e:
            logging.error(f"Error in OrganizationService.update_organization: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Internal server error: {e}")

    def delete_organization(self, user, organization_id: int) -> bool:
        """Delete an organization. Only super admin can do this."""
        try:
            self.validate_super_admin(user)
            db_organization = self.get_organization(user, organization_id)
            if not db_organization:
                return False
            self.db.delete(db_organization)
            self.db.commit()
            return True
        except Exception as e:
            logging.error(f"Error in OrganizationService.delete_organization: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Internal server error: {e}")

    def get_by_name(self, name: str) -> Optional[Organization]:
        """Get an organization by name."""
        try:
            return self.db.query(Organization).filter(Organization.name == name).first()
        except Exception as e:
            logging.error(f"Error in OrganizationService.get_by_name: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Internal server error: {e}") 