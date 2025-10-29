from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Dict, Any

from schemas.organization import OrganizationCreate, OrganizationUpdate, OrganizationResponse
from services.organization_service import OrganizationService
from database import get_db
from dependencies.unified_auth import get_current_user

router = APIRouter(
    tags=["organizations"]
)

@router.post("/", response_model=OrganizationResponse, status_code=status.HTTP_201_CREATED)
def create_organization(
    organization: OrganizationCreate,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Create a new organization."""
    service = OrganizationService(db)
    return service.create_organization(current_user, organization)

@router.get("/{organization_id}", response_model=OrganizationResponse)
def get_organization(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Get an organization by ID."""
    service = OrganizationService(db)
    organization = service.get_organization(current_user, organization_id)
    if not organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    return organization

@router.get("/", response_model=List[OrganizationResponse])
def get_organizations(
    page: int = 0,
    limit: int = 10,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """List all organizations with pagination. Page starts at 0."""
    service = OrganizationService(db)
    skip = page * limit
    return service.get_organizations(current_user, skip=skip, limit=limit)

@router.put("/{organization_id}", response_model=OrganizationResponse)
def update_organization(
    organization_id: int,
    organization: OrganizationUpdate,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Update an organization."""
    service = OrganizationService(db)
    updated_organization = service.update_organization(current_user, organization_id, organization)
    if not updated_organization:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        )
    return updated_organization

@router.delete("/{organization_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_organization(
    organization_id: int,
    db: Session = Depends(get_db),
    current_user: Dict[str, Any] = Depends(get_current_user)
):
    """Delete an organization."""
    service = OrganizationService(db)
    if not service.delete_organization(current_user, organization_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Organization not found"
        ) 