from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from database import get_db
from models.vote import Vote

router = APIRouter(
    prefix="/api",
    tags=["votes"]
)

@router.get("/votes")
def get_votes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """Get all votes - for admin viewing vote hashes without revealing choices"""
    from sqlalchemy import desc
    from datetime import datetime
    
    try:
        votes = db.query(Vote).order_by(desc(Vote.created_at)).offset(skip).limit(limit).all()
        
        result = []
        for vote in votes:
            result.append({
                "id": vote.id,
                "voter_id": vote.voter_id,
                "election_id": vote.election_id,
                "tx_hash": vote.tx_hash or "Pending",
                "block_number": vote.block_number or 0,
                "created_at": vote.created_at.isoformat() if vote.created_at else None,
                # Note: We're NOT including candidate_ids or candidate_votes to maintain privacy
            })
        
        return result
    except Exception as e:
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=f"Error fetching votes: {str(e)}")

