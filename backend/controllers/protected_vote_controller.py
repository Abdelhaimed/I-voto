from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from dependencies.auth import get_current_user, require_voter
from services.vote_token_service import VoteTokenService
from services.authority_token_service import AuthorityTokenService
from services.vote_submission_service import VoteSubmissionService
from schemas.vote_token import VoteTokenIssueRequest, VoteTokenVerifyRequest, VoteTokenConsumeRequest
from schemas.authority_token import AuthorityTokenUseRequest
from schemas.vote import (
    VoteSubmissionRequest,
    AuthorityVoteSubmissionRequest,
    VoteResponse,
    ElectionResultsResponse,
    VoteVerificationRequest,
    VoteVerificationResponse
)
from typing import Dict, Any

router = APIRouter(prefix="/protected", tags=["Protected Voting"])


@router.post(
    "/vote-tokens/issue",
    response_model=Dict[str, Any],
    description="Issue a vote token for the authenticated user.",
    responses={
        200: {
            "description": "Vote token issued successfully",
            "content": {
                "application/json": {
                    "example": {
                        "token": "abc123...",
                        "election_id": 1,
                        "voter_id": 1,
                        "used": False
                    }
                }
            }
        },
        403: {"description": "User not eligible for this election"}
    }
)
def issue_vote_token(
    election_id: int,
    current_user: Dict[str, Any] = Depends(require_voter),
    db: Session = Depends(get_db)
):
    """Issue a vote token for the authenticated user."""
    try:
        vote_token_service = VoteTokenService(db)
        
        # Find the voter record for this user and election
        from models.voter import Voter
        voter = db.query(Voter).filter_by(
            eth_address=current_user["eth_address"],
            election_id=election_id
        ).first()
        
        if not voter:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User not eligible for this election"
            )
        
        # Issue the token
        vote_token = vote_token_service.issue_token(voter.id, election_id)
        
        return {
            "token": vote_token.token,
            "election_id": election_id,
            "voter_id": voter.id,
            "used": vote_token.used
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to issue vote token: {str(e)}"
        )


@router.post(
    "/vote-tokens/verify",
    response_model=Dict[str, Any],
    description="Verify a vote token for the authenticated user.",
    responses={
        200: {
            "description": "Token verification result",
            "content": {
                "application/json": {
                    "example": {
                        "valid": True,
                        "election_id": 1,
                        "voter_id": 1
                    }
                }
            }
        },
        400: {"description": "Invalid or used token"}
    }
)
def verify_vote_token(
    election_id: int,
    token: str,
    current_user: Dict[str, Any] = Depends(require_voter),
    db: Session = Depends(get_db)
):
    """Verify a vote token for the authenticated user."""
    try:
        vote_token_service = VoteTokenService(db)
        
        # Find the voter record for this user and election
        from models.voter import Voter
        voter = db.query(Voter).filter_by(
            eth_address=current_user["eth_address"],
            election_id=election_id
        ).first()
        
        if not voter:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User not eligible for this election"
            )
        
        # Verify the token
        vote_token = vote_token_service.verify_token(election_id, token)
        
        if not vote_token:
            return {"valid": False, "message": "Invalid or used token"}
        
        return {
            "valid": True,
            "election_id": election_id,
            "voter_id": voter.id,
            "token": vote_token.token
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to verify vote token: {str(e)}"
        )


@router.post(
    "/vote-tokens/consume",
    response_model=Dict[str, Any],
    description="Consume a vote token for the authenticated user.",
    responses={
        200: {
            "description": "Token consumed successfully",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "election_id": 1,
                        "voter_id": 1,
                        "used_at": "2024-01-01T12:00:00Z"
                    }
                }
            }
        },
        400: {"description": "Invalid or already used token"}
    }
)
def consume_vote_token(
    election_id: int,
    token: str,
    current_user: Dict[str, Any] = Depends(require_voter),
    db: Session = Depends(get_db)
):
    """Consume a vote token for the authenticated user."""
    try:
        vote_token_service = VoteTokenService(db)
        
        # Find the voter record for this user and election
        from models.voter import Voter
        voter = db.query(Voter).filter_by(
            eth_address=current_user["eth_address"],
            election_id=election_id
        ).first()
        
        if not voter:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User not eligible for this election"
            )
        
        # Consume the token
        vote_token = vote_token_service.consume_token(election_id, token)
        
        # Mark voter as having voted
        voter.has_voted = True
        db.commit()
        
        return {
            "success": True,
            "election_id": election_id,
            "voter_id": voter.id,
            "used_at": vote_token.used_at.isoformat() if vote_token.used_at else None
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to consume vote token: {str(e)}"
        )


@router.post(
    "/authority-tokens/use",
    response_model=Dict[str, Any],
    description="Use an authority-signed token for voting.",
    responses={
        200: {
            "description": "Authority token used successfully",
            "content": {
                "application/json": {
                    "example": {
                        "success": True,
                        "tx_hash": "0xabc123...",
                        "election_id": 1
                    }
                }
            }
        },
        400: {"description": "Invalid signature or token"}
    }
)
def use_authority_token(
    payload: AuthorityTokenUseRequest,
    current_user: Dict[str, Any] = Depends(require_voter),
    db: Session = Depends(get_db)
):
    """Use an authority-signed token for voting."""
    try:
        # Verify the address matches the authenticated user
        if payload.voter_address.lower() != current_user["eth_address"].lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Token address does not match authenticated user"
            )
        
        authority_service = AuthorityTokenService()
        
        # Verify signature first
        is_valid = authority_service.verify_token_signature(
            token_hash=payload.token_hash,
            voter_address=payload.voter_address,
            v=payload.signature["v"],
            r=payload.signature["r"],
            s=payload.signature["s"]
        )
        
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid signature"
            )
        
        # Use token on-chain
        tx_hash = authority_service.use_token_onchain(
            token_hash=payload.token_hash,
            v=payload.signature["v"],
            r=payload.signature["r"],
            s=payload.signature["s"]
        )
        
        # Find the voter record and mark as voted
        from models.voter import Voter
        voter = db.query(Voter).filter_by(
            eth_address=current_user["eth_address"],
            election_id=payload.election_id
        ).first()
        
        if voter:
            voter.has_voted = True
            db.commit()
        
        return {
            "success": True,
            "tx_hash": tx_hash,
            "election_id": payload.election_id,
            "voter_address": payload.voter_address
        }
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to use authority token: {str(e)}"
        )


@router.get(
    "/elections/{election_id}/eligibility",
    response_model=Dict[str, Any],
    description="Check if the authenticated user is eligible to vote in an election.",
    responses={
        200: {
            "description": "Eligibility status",
            "content": {
                "application/json": {
                    "example": {
                        "eligible": True,
                        "election_id": 1,
                        "voter_id": 1,
                        "has_voted": False
                    }
                }
            }
        }
    }
)
def check_eligibility(
    election_id: int,
    current_user: Dict[str, Any] = Depends(require_voter),
    db: Session = Depends(get_db)
):
    """Check if the authenticated user is eligible to vote in an election."""
    try:
        from models.voter import Voter
        voter = db.query(Voter).filter_by(
            eth_address=current_user["eth_address"],
            election_id=election_id
        ).first()
        
        if not voter:
            return {
                "eligible": False,
                "election_id": election_id,
                "message": "User not registered for this election"
            }
        
        return {
            "eligible": True,
            "election_id": election_id,
            "voter_id": voter.id,
            "has_voted": voter.has_voted,
            "status": voter.status
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to check eligibility: {str(e)}"
        )


@router.post(
    "/votes/submit",
    response_model=VoteResponse,
    description="Submit a vote using a vote token.",
    responses={
        200: {
            "description": "Vote submitted successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "voter_id": 1,
                        "election_id": 1,
                        "candidate_ids": [1, 2, 3],
                        "candidate_votes": [10, 5, 2],
                        "tx_hash": "0xabc123...",
                        "block_number": 12345,
                        "gas_used": 150000,
                        "confirmed": True,
                        "token_burned": True,
                        "created_at": "2024-01-01T12:00:00Z"
                    }
                }
            }
        },
        400: {"description": "Invalid token or election data"},
        403: {"description": "User not eligible for this election"}
    }
)
def submit_vote(
    payload: VoteSubmissionRequest,
    current_user: Dict[str, Any] = Depends(require_voter),
    db: Session = Depends(get_db)
):
    """Submit a vote using a vote token."""
    try:
        # Find the voter record for this user and election
        from models.voter import Voter
        voter = db.query(Voter).filter_by(
            eth_address=current_user["eth_address"],
            election_id=payload.election_id
        ).first()
        
        if not voter:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="User not eligible for this election"
            )
        
        # Submit vote using vote submission service
        vote_service = VoteSubmissionService(db)
        vote = vote_service.submit_vote_with_token(
            voter_id=voter.id,
            election_id=payload.election_id,
            candidate_ids=payload.candidate_ids,
            candidate_votes=payload.candidate_votes,
            token=payload.token,
            vote_data=payload.vote_data,
            zk_proof=payload.zk_proof
        )
        
        return vote
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to submit vote: {str(e)}"
        )


@router.post(
    "/votes/submit-authority",
    response_model=VoteResponse,
    description="Submit a vote using an authority-signed token.",
    responses={
        200: {
            "description": "Authority vote submitted successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "voter_id": 1,
                        "election_id": 1,
                        "candidate_ids": [1, 2, 3],
                        "candidate_votes": [10, 5, 2],
                        "tx_hash": "0xdef456...",
                        "block_number": 12346,
                        "gas_used": 200000,
                        "confirmed": True,
                        "token_burned": True,
                        "created_at": "2024-01-01T12:00:00Z"
                    }
                }
            }
        },
        400: {"description": "Invalid signature or token"},
        403: {"description": "User not eligible for this election"}
    }
)
def submit_authority_vote(
    payload: AuthorityVoteSubmissionRequest,
    current_user: Dict[str, Any] = Depends(require_voter),
    db: Session = Depends(get_db)
):
    """Submit a vote using an authority-signed token."""
    try:
        # Verify the address matches the authenticated user
        if current_user["eth_address"].lower() != current_user["eth_address"].lower():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Address mismatch"
            )
        
        # Submit vote using vote submission service
        vote_service = VoteSubmissionService(db)
        vote = vote_service.submit_vote_with_authority_token(
            voter_address=current_user["eth_address"],
            election_id=payload.election_id,
            candidate_ids=payload.candidate_ids,
            candidate_votes=payload.candidate_votes,
            token_hash=payload.token_hash,
            signature=payload.signature,
            vote_data=payload.vote_data,
            zk_proof=payload.zk_proof
        )
        
        return vote
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to submit authority vote: {str(e)}"
        )


@router.get(
    "/votes/{tx_hash}",
    response_model=VoteResponse,
    description="Get vote details by transaction hash.",
    responses={
        200: {
            "description": "Vote details retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "id": 1,
                        "voter_id": 1,
                        "election_id": 1,
                        "candidate_id": 1,
                        "tx_hash": "0xabc123...",
                        "block_number": 12345,
                        "confirmed": True
                    }
                }
            }
        },
        404: {"description": "Vote not found"}
    }
)
def get_vote(
    tx_hash: str,
    current_user: Dict[str, Any] = Depends(require_voter),
    db: Session = Depends(get_db)
):
    """Get vote details by transaction hash."""
    try:
        vote_service = VoteSubmissionService(db)
        vote = vote_service.get_vote_by_tx_hash(tx_hash)
        
        if not vote:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Vote not found"
            )
        
        # Check if user has access to this vote
        if vote.voter.eth_address.lower() != current_user["eth_address"].lower():
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Access denied to this vote"
            )
        
        return vote
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get vote: {str(e)}"
        )


@router.get(
    "/elections/{election_id}/results",
    response_model=ElectionResultsResponse,
    description="Get election results from on-chain data.",
    responses={
        200: {
            "description": "Election results retrieved successfully",
            "content": {
                "application/json": {
                    "example": {
                        "election_id": 1,
                        "total_votes": 150,
                        "results": [
                            {
                                "candidate_id": 1,
                                "candidate_name": "John Doe",
                                "votes": 75
                            },
                            {
                                "candidate_id": 2,
                                "candidate_name": "Jane Smith",
                                "votes": 75
                            }
                        ]
                    }
                }
            }
        }
    }
)
def get_election_results(
    election_id: int,
    current_user: Dict[str, Any] = Depends(require_voter),
    db: Session = Depends(get_db)
):
    """Get election results from on-chain data."""
    try:
        vote_service = VoteSubmissionService(db)
        results = vote_service.get_election_results(election_id)
        
        return results
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get election results: {str(e)}"
        )


@router.post(
    "/votes/verify",
    response_model=VoteVerificationResponse,
    description="Verify a vote exists on-chain.",
    responses={
        200: {
            "description": "Vote verification result",
            "content": {
                "application/json": {
                    "example": {
                        "tx_hash": "0xabc123...",
                        "exists_onchain": True,
                        "confirmed": True,
                        "block_number": 12345
                    }
                }
            }
        }
    }
)
def verify_vote(
    payload: VoteVerificationRequest,
    current_user: Dict[str, Any] = Depends(require_voter),
    db: Session = Depends(get_db)
):
    """Verify a vote exists on-chain."""
    try:
        vote_service = VoteSubmissionService(db)
        
        # Check if vote exists in database
        vote = vote_service.get_vote_by_tx_hash(payload.tx_hash)
        if not vote:
            return VoteVerificationResponse(
                tx_hash=payload.tx_hash,
                exists_onchain=False,
                confirmed=False
            )
        
        # Verify on-chain
        exists_onchain = vote_service.verify_vote_onchain(payload.tx_hash)
        
        return VoteVerificationResponse(
            tx_hash=payload.tx_hash,
            exists_onchain=exists_onchain,
            confirmed=vote.confirmed,
            block_number=vote.block_number
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to verify vote: {str(e)}"
        )


@router.get(
    "/elections/{election_id}/votes",
    response_model=list[VoteResponse],
    description="Get all votes for an election (admin only).",
    responses={
        200: {
            "description": "Election votes retrieved successfully",
            "content": {
                "application/json": {
                    "example": [
                        {
                            "id": 1,
                            "voter_id": 1,
                            "election_id": 1,
                            "candidate_id": 1,
                            "tx_hash": "0xabc123...",
                            "confirmed": True
                        }
                    ]
                }
            }
        },
        403: {"description": "Admin access required"}
    }
)
def get_election_votes(
    election_id: int,
    current_user: Dict[str, Any] = Depends(require_voter),
    db: Session = Depends(get_db)
):
    """Get all votes for an election (admin only)."""
    try:
        # Check if user is admin or org admin
        if "admin" not in current_user.get("roles", []) and "org_admin" not in current_user.get("roles", []):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Admin access required"
            )
        
        vote_service = VoteSubmissionService(db)
        votes = vote_service.get_election_votes(election_id)
        
        return votes
        
    except HTTPException as e:
        raise e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to get election votes: {str(e)}"
        )
