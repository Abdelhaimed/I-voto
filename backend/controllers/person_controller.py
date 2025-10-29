from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from schemas.person import PersonCreate, PersonUpdate, PersonResponse
from services.person_service import PersonService
from database import get_db
from dependencies.unified_auth import get_current_user

router = APIRouter(
    prefix="/persons",
    tags=["persons"]
)

@router.post("/", response_model=PersonResponse, status_code=status.HTTP_201_CREATED)
def create_person(
    person: PersonCreate,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Create a new person."""
    service = PersonService(db)
    
    # Check if person with same email exists
    if service.get_person_by_email(person.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Check if person with same document_id exists
    if service.get_person_by_document_id(person.document_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Document ID already registered"
        )
    
    return service.create_person(current_user, person)

@router.get("/{person_id}", response_model=PersonResponse)
def get_person(
    person_id: int,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get a person by ID."""
    service = PersonService(db)
    person = service.get_person(current_user, person_id)
    if not person:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Person not found"
        )
    return person

@router.get("/", response_model=List[PersonResponse])
def get_persons(
    page: int = 0,
    limit: int = 10,
    organization_id: int = None,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """List all persons with pagination. Optionally filter by organization."""
    service = PersonService(db)
    skip = page * limit
    
    if organization_id:
        return service.get_persons_by_organization(current_user, organization_id, skip=skip, limit=limit)
    return service.get_persons(current_user, skip=skip, limit=limit)

@router.put("/{person_id}", response_model=PersonResponse)
def update_person(
    person_id: int,
    person: PersonUpdate,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Update a person."""
    service = PersonService(db)
    
    # If email is being updated, check it's not already taken
    if person.email:
        existing_person = service.get_person_by_email(person.email)
        if existing_person and existing_person.id != person_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    updated_person = service.update_person(current_user, person_id, person)
    if not updated_person:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Person not found"
        )
    return updated_person

@router.delete("/{person_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_person(
    person_id: int,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Delete a person."""
    service = PersonService(db)
    if not service.delete_person(current_user, person_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Person not found"
        ) 