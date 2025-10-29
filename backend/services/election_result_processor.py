from sqlalchemy.orm import Session
from typing import Dict, Any, List
from datetime import datetime, timezone, timedelta
import logging
import asyncio
from services.vote_counting_service import VoteCountingService
from models.election import Election
from database import get_db

class ElectionResultProcessor:
    """
    Background service for processing election results after deadlines.
    Handles automatic result calculation and verification.
    """
    
    def __init__(self):
        self.processing_elections = set()
        self.logger = logging.getLogger(__name__)
    
    async def process_finished_elections(self):
        """
        Process all elections that have passed their deadline.
        This should be called periodically (e.g., every minute).
        """
        try:
            # Get database session
            db = next(get_db())
            
            # Find elections that have finished but haven't been processed
            current_time = datetime.now(timezone.utc)
            finished_elections = db.query(Election).filter(
                Election.end_time <= current_time,
                Election.status != "completed"  # Assuming you have a status field
            ).all()
            
            for election in finished_elections:
                if election.id not in self.processing_elections:
                    await self.process_election_results(election.id)
            
            db.close()
            
        except Exception as e:
            self.logger.error(f"Error processing finished elections: {e}")
    
    async def process_election_results(self, election_id: int) -> Dict[str, Any]:
        """
        Process results for a specific election.
        """
        if election_id in self.processing_elections:
            return {"status": "already_processing", "election_id": election_id}
        
        self.processing_elections.add(election_id)
        
        try:
            db = next(get_db())
            vote_counting_service = VoteCountingService(db)
            
            # Check if election is actually finished
            if not vote_counting_service.is_election_finished(election_id):
                self.processing_elections.discard(election_id)
                return {"status": "not_finished", "election_id": election_id}
            
            # Get results with verification
            results = vote_counting_service.get_election_results_with_verification(election_id)
            
            # Update election status in database
            election = db.query(Election).filter_by(id=election_id).first()
            if election:
                # You might want to add a status field to your Election model
                # election.status = "completed"
                # election.results_calculated_at = datetime.now(timezone.utc)
                db.commit()
            
            self.logger.info(f"Successfully processed results for election {election_id}")
            
            return {
                "status": "completed",
                "election_id": election_id,
                "results": results,
                "processed_at": datetime.now(timezone.utc).isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Error processing election {election_id}: {e}")
            return {
                "status": "error",
                "election_id": election_id,
                "error": str(e)
            }
        finally:
            self.processing_elections.discard(election_id)
            db.close()
    
    async def process_specific_election(self, election_id: int) -> Dict[str, Any]:
        """
        Manually trigger processing for a specific election.
        """
        return await self.process_election_results(election_id)
    
    async def get_processing_status(self) -> Dict[str, Any]:
        """
        Get status of currently processing elections.
        """
        return {
            "processing_elections": list(self.processing_elections),
            "count": len(self.processing_elections),
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
    
    async def start_background_processor(self, interval_seconds: int = 60):
        """
        Start the background processor that checks for finished elections.
        """
        self.logger.info(f"Starting election result processor with {interval_seconds}s interval")
        
        while True:
            try:
                await self.process_finished_elections()
                await asyncio.sleep(interval_seconds)
            except Exception as e:
                self.logger.error(f"Error in background processor: {e}")
                await asyncio.sleep(interval_seconds)
    
    def get_elections_needing_processing(self) -> List[Dict[str, Any]]:
        """
        Get list of elections that need result processing.
        """
        try:
            db = next(get_db())
            current_time = datetime.now(timezone.utc)
            
            elections = db.query(Election).filter(
                Election.end_time <= current_time,
                Election.status != "completed"
            ).all()
            
            result = []
            for election in elections:
                result.append({
                    "election_id": election.id,
                    "title": election.title,
                    "end_time": election.end_time.isoformat() if election.end_time else None,
                    "time_since_end": (current_time - election.end_time).total_seconds() if election.end_time else None,
                    "processing": election.id in self.processing_elections
                })
            
            db.close()
            return result
            
        except Exception as e:
            self.logger.error(f"Error getting elections needing processing: {e}")
            return []

# Global instance
election_processor = ElectionResultProcessor()
