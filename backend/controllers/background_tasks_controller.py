from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
from sqlalchemy.orm import Session
from typing import Dict, Any, List
from dependencies.auth import get_current_user
from services.election_result_processor import election_processor
from database import get_db
from models.user import User
import logging

router = APIRouter(prefix="/api/v1/background-tasks", tags=["background-tasks"])

@router.post("/process-election/{election_id}")
async def process_election_background(
    election_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Manually trigger election result processing in the background.
    """
    try:
        # Add to background tasks
        background_tasks.add_task(election_processor.process_specific_election, election_id)
        
        return {
            "message": f"Election {election_id} processing started in background",
            "election_id": election_id,
            "status": "queued"
        }
    except Exception as e:
        logging.error(f"Error queuing election processing: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to queue election processing"
        )

@router.get("/processing-status")
async def get_processing_status(
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Get status of currently processing elections.
    """
    try:
        status_info = await election_processor.get_processing_status()
        return status_info
    except Exception as e:
        logging.error(f"Error getting processing status: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get processing status"
        )

@router.get("/elections-needing-processing")
async def get_elections_needing_processing(
    current_user: User = Depends(get_current_user)
) -> List[Dict[str, Any]]:
    """
    Get list of elections that need result processing.
    """
    try:
        elections = election_processor.get_elections_needing_processing()
        return elections
    except Exception as e:
        logging.error(f"Error getting elections needing processing: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to get elections needing processing"
        )

@router.post("/process-all-finished")
async def process_all_finished_elections(
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Process all finished elections that haven't been processed yet.
    """
    try:
        # Add to background tasks
        background_tasks.add_task(election_processor.process_finished_elections)
        
        return {
            "message": "Processing all finished elections started in background",
            "status": "queued"
        }
    except Exception as e:
        logging.error(f"Error queuing all elections processing: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to queue all elections processing"
        )
