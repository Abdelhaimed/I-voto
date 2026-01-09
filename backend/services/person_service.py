from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import List, Optional
from datetime import datetime
import logging
from fastapi import HTTPException, status

from models.person import Person
from schemas.person import PersonCreate, PersonUpdate
from models.organization import Organization
from models.user import UserType

class PersonService:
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

    def create_person(self, user, person: PersonCreate) -> Person:
        """Create a new person."""
        try:
            self.validate_super_admin(user)
            
            # Check if organization exists
            org = self.db.query(Organization).filter(Organization.id == person.organization_id).first()
            if not org:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Organization with id {person.organization_id} does not exist"
                )
            db_person = Person(
                first_name=person.first_name,
                last_name=person.last_name,
                email=person.email,
                document_id=person.document_id,
                phone_number=person.phone_number,
                address=person.address,
                organization_id=person.organization_id,
                created_at=datetime.utcnow(),
                updated_at=datetime.utcnow()
            )
            self.db.add(db_person)
            self.db.commit()
            self.db.refresh(db_person)
            return db_person
        except Exception as e:
            logging.error(f"Error in PersonService.create_person: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Internal server error: {e}")

    def get_person(self, user, person_id: int) -> Optional[Person]:
        """Get a person by ID."""
        from models.user import User
        self.validate_super_admin(user)
        return self.db.query(Person).outerjoin(User).filter(Person.id == person_id).first()

    def get_person_by_email(self, email: str) -> Optional[Person]:
        """Get a person by email."""
        return self.db.query(Person).filter(Person.email == email).first()

    def get_person_by_document_id(self, document_id: str) -> Optional[Person]:
        """Get a person by document ID."""
        return self.db.query(Person).filter(Person.document_id == document_id).first()

    def get_persons(self, user, skip: int = 0, limit: int = 10) -> List[Person]:
        """Get all persons with pagination and organization name, ordered by newest first."""
        self.validate_super_admin(user)
        return self.db.query(Person).join(Organization).order_by(desc(Person.created_at)).offset(skip).limit(limit).all()

    def get_persons_by_organization(self, user, organization_id: int, skip: int = 0, limit: int = 10) -> List[Person]:
        """Get all persons in an organization with pagination and organization name, ordered by newest first."""
        self.validate_super_admin(user)
        return self.db.query(Person)\
            .join(Organization)\
            .filter(Person.organization_id == organization_id)\
            .order_by(desc(Person.created_at))\
            .offset(skip)\
            .limit(limit)\
            .all()

    def update_person(self, user, person_id: int, person: PersonUpdate) -> Optional[Person]:
        """Update a person."""
        self.validate_super_admin(user)
        db_person = self.get_person(user, person_id)
        if not db_person:
            return None

        update_data = person.dict(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_person, field, value)
        
        db_person.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(db_person)
        return db_person

    def delete_person(self, user, person_id: int) -> bool:
        """Delete a person."""
        self.validate_super_admin(user)
        db_person = self.get_person(user, person_id)
        if not db_person:
            return False

        self.db.delete(db_person)
        self.db.commit()
        return True 