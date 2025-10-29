from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from database import get_db
from services.organization_chain_service import OrganizationChainService
from schemas.organization_chain import (
    RegisterOrgOnChainRequest,
    RegisterOrgOnChainResponse,
    GetOrgOnChainIdResponse,
)


router = APIRouter(prefix="/organizations", tags=["Organizations (Chain)"])


@router.post(
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    "/{organization_id}/register-onchain",
    response_model=RegisterOrgOnChainResponse,
    description="Register an organization on the OrganizationRegistry smart contract.",
    responses={
        200: {
            "description": "Organization registered on-chain",
            "content": {"application/json": {"example": {"tx_hash": "0xabc123..."}}},
        },
        400: {"description": "Invalid input or configuration"},
    },
)
def register_org_on_chain(
    organization_id: int = Path(..., description="Organization ID in the database"),
    payload: RegisterOrgOnChainRequest = None,
    db: Session = Depends(get_db),
):
    # Optionally: validate organization exists in DB
    try:
        service = OrganizationChainService()
        tx_hash = service.register_organization(org_address=payload.org_address, org_id=organization_id)
        return {"tx_hash": tx_hash}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/onchain/org-id",
    response_model=GetOrgOnChainIdResponse,
    description="Get on-chain orgId for a given org address.",
)
def get_onchain_org_id(org_address: str):
    try:
        service = OrganizationChainService()
        org_id = service.get_org_id(org_address)
        return {"org_id": org_id}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


