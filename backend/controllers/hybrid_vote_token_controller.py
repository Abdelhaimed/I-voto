from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from services.hybrid_vote_token_service import HybridVoteTokenService
from schemas.vote_token import VoteTokenIssueRequest, VoteTokenVerifyRequest, VoteTokenConsumeRequest
from typing import Dict, Any


router = APIRouter(prefix="/hybrid-vote-tokens", tags=["Hybrid Vote Tokens"])


@router.post(
    "/issue",
    response_model=Dict[str, Any],
    description="Issue a vote token with both database and blockchain registration.",
    responses={
        200: {
            "description": "Token issued with comprehensive status",
            "content": {
                "application/json": {
                    "example": {
                        "db_success": True,
                        "chain_success": True,
                        "token": "abc123...",
                        "db_token_id": 1,
                        "chain_tx_hash": "0xdef456...",
                        "errors": []
                    }
                }
            }
        },
        400: {"description": "Invalid input or configuration error"}
    }
)
def issue_token_hybrid(
    payload: VoteTokenIssueRequest,
    db: Session = Depends(get_db)
):
    service = HybridVoteTokenService(db)
    result = service.issue_token_hybrid(
        voter_id=payload.voter_id,
        election_id=payload.election_id
    )
    
    if not result["db_success"]:
        raise HTTPException(status_code=400, detail=f"Failed to create token: {result['errors']}")
    
    return result


@router.post(
    "/verify",
    response_model=Dict[str, Any],
    description="Verify a token against both database and blockchain.",
    responses={
        200: {
            "description": "Token verification with comprehensive status",
            "content": {
                "application/json": {
                    "example": {
                        "db_valid": True,
                        "chain_valid": True,
                        "db_used": False,
                        "chain_used": False,
                        "token_data": {
                            "id": 1,
                            "voter_id": 10,
                            "election_id": 5,
                            "used": False,
                            "created_at": "2025-09-24T12:00:00Z",
                            "used_at": None
                        },
                        "errors": []
                    }
                }
            }
        },
        400: {"description": "Invalid token or verification error"}
    }
)
def verify_token_hybrid(
    payload: VoteTokenVerifyRequest,
    db: Session = Depends(get_db)
):
    service = HybridVoteTokenService(db)
    result = service.verify_token_hybrid(
        election_id=payload.election_id,
        token=payload.token
    )
    
    if not result["db_valid"]:
        raise HTTPException(status_code=400, detail=f"Invalid token: {result['errors']}")
    
    return result


@router.post(
    "/consume",
    response_model=Dict[str, Any],
    description="Consume a token in both database and blockchain.",
    responses={
        200: {
            "description": "Token consumed with comprehensive status",
            "content": {
                "application/json": {
                    "example": {
                        "db_success": True,
                        "chain_success": True,
                        "token_data": {
                            "id": 1,
                            "voter_id": 10,
                            "election_id": 5,
                            "used": True,
                            "used_at": "2025-09-24T12:10:00Z"
                        },
                        "chain_tx_hash": "0xghi789...",
                        "errors": []
                    }
                }
            }
        },
        400: {"description": "Token not found or already used"}
    }
)
def consume_token_hybrid(
    payload: VoteTokenConsumeRequest,
    db: Session = Depends(get_db)
):
    service = HybridVoteTokenService(db)
    result = service.consume_token_hybrid(
        election_id=payload.election_id,
        token=payload.token
    )
    
    if not result["db_success"]:
        raise HTTPException(status_code=400, detail=f"Failed to consume token: {result['errors']}")
    
    return result


@router.post(
    "/sync/{election_id}/{token}",
    response_model=Dict[str, Any],
    description="Synchronize token status between database and blockchain.",
    responses={
        200: {
            "description": "Token synchronization status",
            "content": {
                "application/json": {
                    "example": {
                        "synced": True,
                        "db_state": {"exists": True, "used": False},
                        "chain_state": {"used": False},
                        "action_taken": "States already synchronized",
                        "errors": []
                    }
                }
            }
        }
    }
)
def sync_token_status(
    election_id: int,
    token: str,
    db: Session = Depends(get_db)
):
    service = HybridVoteTokenService(db)
    result = service.sync_token_status(election_id, token)
    return result
