from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from database import get_db
from services.voter_registry_chain_service import VoterRegistryChainService
from schemas.vote_token import VoteTokenIssueRequest, VoteTokenConsumeRequest
from typing import Dict


router = APIRouter(prefix="/voter-registry", tags=["Voter Registry (Chain)"])


@router.post(
    "/create-token",
    response_model=Dict[str, str],
    description="Create a vote token on-chain for a voter in an election.",
    responses={
        200: {
            "description": "Vote token created on-chain",
            "content": {"application/json": {"example": {"tx_hash": "0xabc123..."}}},
        },
        400: {"description": "Invalid input or configuration"},
    },
)
def create_vote_token_onchain(
    payload: VoteTokenIssueRequest,
    db: Session = Depends(get_db),
):
    try:
        service = VoterRegistryChainService()
        # For now, using election_id as org_id (you may want to get actual org_id from election)
        tx_hash = service.create_vote_token(
            voter_id=payload.voter_id,
            election_id=payload.election_id,
            token="generated_token_placeholder",  # You'd generate this
            org_id=payload.election_id  # This should be the actual org_id
        )
        return {"tx_hash": tx_hash}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post(
    "/use-token",
    response_model=Dict[str, str],
    description="Use a vote token on-chain (mark as used).",
    responses={
        200: {
            "description": "Vote token used on-chain",
            "content": {"application/json": {"example": {"tx_hash": "0xdef456..."}}},
        },
        400: {"description": "Invalid input or token already used"},
    },
)
def use_vote_token_onchain(
    payload: VoteTokenConsumeRequest,
    db: Session = Depends(get_db),
):
    try:
        service = VoterRegistryChainService()
        tx_hash = service.use_vote_token(
            election_id=payload.election_id,
            token=payload.token
        )
        return {"tx_hash": tx_hash}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/check-token/{election_id}/{token}",
    response_model=Dict[str, bool],
    description="Check if a token is used on-chain.",
)
def check_token_used(
    election_id: int = Path(..., description="Election ID"),
    token: str = Path(..., description="Token string"),
):
    try:
        service = VoterRegistryChainService()
        is_used = service.is_token_used(election_id, token)
        return {"used": is_used}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get(
    "/has-token/{voter_id}/{election_id}",
    response_model=Dict[str, bool],
    description="Check if voter has a token for election on-chain.",
)
def check_voter_has_token(
    voter_id: int = Path(..., description="Voter ID"),
    election_id: int = Path(..., description="Election ID"),
):
    try:
        service = VoterRegistryChainService()
        has_token = service.has_vote_token(voter_id, election_id)
        return {"has_token": has_token}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

