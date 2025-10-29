from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from dependencies.auth import get_current_user
from services.vote_counting_service import VoteCountingService
from database import get_db
from models.user import User
import logging

router = APIRouter(prefix="/api/v1/election-results", tags=["election-results"])

@router.get("/{election_id}/results")
async def get_election_results(
    election_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get election results with off-chain counting and on-chain verification.
    Only available after election deadline has passed.
    """
    try:
        vote_counting_service = VoteCountingService(db)
        results = vote_counting_service.get_election_results_with_verification(election_id)
        return results
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting election results: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get election results"
        )

@router.get("/{election_id}/results/offchain")
async def get_offchain_results(
    election_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get election results from off-chain database only.
    Useful for quick results before on-chain verification.
    """
    try:
        vote_counting_service = VoteCountingService(db)
        results = vote_counting_service.count_votes_offchain(election_id)
        return results
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting off-chain results: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get off-chain results"
        )

@router.get("/{election_id}/verification")
async def verify_election_onchain(
    election_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Verify election results against on-chain data.
    Returns verification status and on-chain vote details.
    """
    try:
        vote_counting_service = VoteCountingService(db)
        verification = vote_counting_service.verify_votes_onchain(election_id)
        return verification
    except Exception as e:
        logging.error(f"Error verifying election on-chain: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to verify election on-chain"
        )

@router.get("/{election_id}/candidate/{candidate_id}/votes")
async def get_candidate_votes(
    election_id: int,
    candidate_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get vote count for a specific candidate in an election.
    Includes both off-chain and on-chain verification.
    """
    try:
        vote_counting_service = VoteCountingService(db)
        candidate_votes = vote_counting_service.get_candidate_vote_count(election_id, candidate_id)
        return candidate_votes
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting candidate votes: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get candidate votes"
        )

@router.post("/{election_id}/recalculate")
async def recalculate_results(
    election_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Recalculate election results from scratch.
    Useful for auditing or refreshing results.
    """
    try:
        vote_counting_service = VoteCountingService(db)
        results = vote_counting_service.recalculate_election_results(election_id)
        return results
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error recalculating results: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to recalculate results"
        )

@router.get("/{election_id}/status")
async def get_election_status(
    election_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get election status including whether it's finished and results are available.
    """
    try:
        vote_counting_service = VoteCountingService(db)
        is_finished = vote_counting_service.is_election_finished(election_id)
        
        # Get basic election info
        from models.election import Election
        election = db.query(Election).filter_by(id=election_id).first()
        
        if not election:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Election not found")
        
        return {
            "election_id": election_id,
            "election_title": election.title,
            "is_finished": is_finished,
            "start_time": election.start_time.isoformat() if election.start_time else None,
            "end_time": election.end_time.isoformat() if election.end_time else None,
            "results_available": is_finished,
            "current_time": vote_counting_service.datetime.now(timezone.utc).isoformat()
        }
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting election status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get election status"
        )

@router.get("/{election_id}/summary")
async def get_election_summary(
    election_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get a summary of election results including winner and key statistics.
    """
    try:
        vote_counting_service = VoteCountingService(db)
        
        # Check if election is finished
        if not vote_counting_service.is_election_finished(election_id):
            return {
                "election_id": election_id,
                "status": "ongoing",
                "message": "Election is still in progress. Results will be available after the deadline."
            }
        
        # Get full results
        results = vote_counting_service.get_election_results_with_verification(election_id)
        
        # Create summary
        summary = {
            "election_id": election_id,
            "election_title": results["election_title"],
            "status": "completed",
            "total_votes": results["total_votes"],
            "total_voters": results["total_voters"],
            "winner": results["winner"],
            "verification_status": results["verification_status"],
            "top_candidates": results["results"][:3] if len(results["results"]) >= 3 else results["results"],
            "counted_at": results["counted_at"],
            "finalized": results["finalized"]
        }
        
        return summary
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error getting election summary: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get election summary"
        )
