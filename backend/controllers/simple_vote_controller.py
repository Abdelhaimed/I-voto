from fastapi import APIRouter, Depends, HTTPException, status, Body
from sqlalchemy.orm import Session
from typing import Dict, Any
import traceback
import logging
from database import get_db
from pydantic import BaseModel
from services.vote_token_service import VoteTokenService
from models.vote import Vote
from models.voter import Voter
from models.election import Election
from services.vote_submission_service import VoteSubmissionService

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/votes",
    tags=["Simple Vote Submission"]
)

class SimpleVoteSubmissionRequest(BaseModel):
    election_id: int
    candidate_ids: list[int]
    candidate_votes: list[int]
    token: str
    eth_address: str

@router.post("/submit-simple")
def submit_vote_simple(
    request: SimpleVoteSubmissionRequest,
    db: Session = Depends(get_db)
):
    """
    Simple vote submission using only the vote token.
    No authentication required - the token itself provides the authorization.
    """
    try:
        # Find the voter by eth_address and election_id
        from sqlalchemy import func
        voter = db.query(Voter).filter(
            func.lower(Voter.eth_address) == func.lower(request.eth_address),
            Voter.election_id == request.election_id
        ).first()
        
        if not voter:
            raise HTTPException(
                status_code=404,
                detail="Voter not found for this election"
            )
        
        # Submit vote using vote submission service
        logger.info(f"Attempting to submit vote for voter {voter.id}, election {request.election_id}")
        logger.info(f"Candidate IDs: {request.candidate_ids}, Votes: {request.candidate_votes}")
        
        vote_service = VoteSubmissionService(db)
        
        try:
            vote = vote_service.submit_vote_with_token(
                voter_id=voter.id,
                election_id=request.election_id,
                candidate_ids=request.candidate_ids,
                candidate_votes=request.candidate_votes,
                token=request.token,
                vote_data=None,
                zk_proof=None
            )
            logger.info(f"Vote submitted successfully: {vote.id}")
        except Exception as e:
            logger.error(f"Error in VoteSubmissionService: {str(e)}")
            logger.error(f"Full traceback: {traceback.format_exc()}")
            raise
        
        return {
            "id": vote.id,
            "voter_id": vote.voter_id,
            "election_id": vote.election_id,
            "candidate_ids": vote.candidate_ids if hasattr(vote, 'candidate_ids') else [],
            "candidate_votes": vote.candidate_votes if hasattr(vote, 'candidate_votes') else [],
            "tx_hash": vote.tx_hash,
            "block_number": vote.block_number,
            "gas_used": vote.gas_used,
            "confirmed": vote.confirmed,
            "token_burned": vote.token_burned,
            "created_at": vote.created_at.isoformat() if vote.created_at else None
        }
        
    except HTTPException as e:
        # Re-raise HTTP exceptions as they are already properly formatted
        raise e
    except Exception as e:
        error_traceback = traceback.format_exc()
        logger.error(f"Error submitting vote: {str(e)}")
        logger.error(f"Traceback: {error_traceback}")
        
        # Provide clear error messages based on the error type
        error_message = str(e)
        
        # Check for common errors
        if "from field must match" in error_message or "must match key" in error_message:
            raise HTTPException(
                status_code=400,
                detail="Vote submission error: Address mismatch. Please contact support."
            )
        elif "Token already used" in error_message or "already used" in error_message:
            raise HTTPException(
                status_code=400,
                detail="This vote token has already been used. You cannot vote twice."
            )
        elif "Election deadline has passed" in error_message:
            raise HTTPException(
                status_code=400,
                detail="The election deadline has passed. Voting is no longer available."
            )
        elif "Voter not found" in error_message:
            raise HTTPException(
                status_code=404,
                detail="You are not registered as a voter for this election."
            )
        elif "onlyRegisteredOrg" in error_message or "Not authorized" in error_message:
            raise HTTPException(
                status_code=400,
                detail="Unable to submit vote: Organization not authorized. Please contact support."
            )
        elif "not found" in error_message.lower():
            raise HTTPException(
                status_code=404,
                detail=error_message
            )
        else:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to submit vote: {error_message}"
            )
