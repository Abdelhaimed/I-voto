from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.election import Election
from schemas.election import ElectionCreate, ElectionUpdate
import logging
from datetime import datetime, timezone
from services.election_chain_service import ElectionChainService
from models.organization import Organization
from models.user import UserType

class ElectionService:
    def __init__(self, db: Session):
        self.db = db

    def validate_super_admin(self, user) -> None:
        """Validate if user is a super admin."""
        if not user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Authentication required"
            )
        
        # Check if user has super admin role or user_type
        user_type = user.get("user_type") if isinstance(user, dict) else getattr(user, "user_type", None)
        roles = user.get("roles", []) if isinstance(user, dict) else getattr(user, "roles", [])
        
        # Debug logging for frontend requests
        print(f"DEBUG FRONTEND: validate_super_admin - user_type: {user_type}, roles: {roles}")
        print(f"DEBUG FRONTEND: user_type type: {type(user_type)}")
        print(f"DEBUG FRONTEND: UserType.SUPER_ADMIN: {UserType.SUPER_ADMIN}")
        print(f"DEBUG FRONTEND: user_type == UserType.SUPER_ADMIN: {user_type == UserType.SUPER_ADMIN}")
        print(f"DEBUG FRONTEND: 'super_admin' in roles: {'super_admin' in roles}")
        
        if user_type != UserType.SUPER_ADMIN and "super_admin" not in roles:
            print(f"DEBUG FRONTEND: Validation FAILED - user_type: {user_type}, roles: {roles}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Only super administrators can perform this action"
            )
        else:
            print(f"DEBUG FRONTEND: Validation PASSED - user_type: {user_type}, roles: {roles}")

    def validate_election_access(self, user, election_id: int = None) -> None:
        """Validate if user has access to elections (super admin or org admin)."""
        if not user:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Authentication required"
            )
        
        # Check if user is super admin
        user_type = user.get("user_type") if isinstance(user, dict) else getattr(user, "user_type", None)
        roles = user.get("roles", []) if isinstance(user, dict) else getattr(user, "roles", [])
        
        if user_type == UserType.SUPER_ADMIN or "super_admin" in roles:
            return
            
        # For org admin, we'd need to check organization access
        # For now, allow super admin only
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have access to elections"
        )

    def create_election(self, user, election: ElectionCreate) -> Election:
        """Create a new election. Only super admin can do this."""
        try:
            from models.candidate_list import CandidateList
            from models.candidate import Candidate, candidate_list_candidates
            
            self.validate_super_admin(user)
            db_election = Election(
                title=election.title,
                description=election.description,
                organization_id=election.organization_id,
                start_time=election.start_time,
                end_time=election.end_time
            )
            self.db.add(db_election)
            self.db.commit()
            self.db.refresh(db_election)
            
            # Create candidate lists if provided
            if election.candidate_lists:
                for cl_data in election.candidate_lists:
                    if hasattr(cl_data, 'dict'):
                        cl_name = cl_data.dict().get('name')
                        candidates = cl_data.dict().get('candidates', [])
                    else:
                        cl_name = cl_data.get('name')
                        candidates = cl_data.get('candidates', [])
                    
                    # Create candidate list
                    candidate_list = CandidateList(
                        name=cl_name,
                        election_id=db_election.id
                    )
                    self.db.add(candidate_list)
                    self.db.commit()
                    self.db.refresh(candidate_list)
                    
                    # Create candidates
                    for candidate_address in candidates:
                        # Check if candidate already exists for this address
                        from models.person import Person
                        from models.user_address import UserAddress
                        
                        # First check if we already have a person with this address
                        existing_person = None
                        user_address = self.db.query(UserAddress).filter_by(eth_address=candidate_address, is_active=True).first()
                        
                        if user_address:
                            # We have a user with this address, get their person
                            person_id = user_address.user.person_id if user_address.user else None
                            if person_id:
                                existing_person = self.db.query(Person).filter_by(id=person_id).first()
                        
                        # Use existing person or create new one
                        if existing_person:
                            person = existing_person
                        else:
                            # Check if person with this document_id already exists
                            doc_id = f"candidate-{candidate_address}"
                            existing_person_by_doc = self.db.query(Person).filter_by(document_id=doc_id).first()
                            
                            if existing_person_by_doc:
                                person = existing_person_by_doc
                            else:
                                # Create new person
                                person = Person(
                                    first_name=f"Candidate-{candidate_address[:8]}",
                                    last_name="",
                                    email=f"{candidate_address}@candidate.local",
                                    document_id=doc_id,
                                    organization_id=election.organization_id
                                )
                                self.db.add(person)
                                self.db.commit()
                                self.db.refresh(person)
                        
                        # Create candidate if doesn't exist
                        existing_candidate = self.db.query(Candidate).filter_by(person_id=person.id).first()
                        
                        if not existing_candidate:
                            candidate = Candidate(
                                person_id=person.id,
                                onchain_address=candidate_address
                            )
                            self.db.add(candidate)
                            self.db.commit()
                            self.db.refresh(candidate)
                        else:
                            candidate = existing_candidate
                        
                        # Associate candidate with candidate list (check for duplicate)
                        from sqlalchemy import and_, select
                        existing_assoc = self.db.execute(
                            select(candidate_list_candidates).where(
                                and_(
                                    candidate_list_candidates.c.candidate_list_id == candidate_list.id,
                                    candidate_list_candidates.c.candidate_id == candidate.id
                                )
                            )
                        ).first()
                        
                        if not existing_assoc:
                            stmt = candidate_list_candidates.insert().values(
                                candidate_list_id=candidate_list.id,
                                candidate_id=candidate.id
                            )
                            self.db.execute(stmt)
                            self.db.commit()
            # On-chain registration
            org = self.db.query(Organization).filter_by(id=election.organization_id).first()
            if org is None:
                raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Organization not found")

            start_unix = int(db_election.start_time.replace(tzinfo=timezone.utc).timestamp()) if db_election.start_time else 0
            end_unix = int(db_election.end_time.replace(tzinfo=timezone.utc).timestamp()) if db_election.end_time else 0

            # Collect all candidate addresses from candidate lists
            all_candidate_addresses = []
            if election.candidate_lists:
                for cl_data in election.candidate_lists:
                    if hasattr(cl_data, 'dict'):
                        candidates = cl_data.dict().get('candidates', [])
                    else:
                        candidates = cl_data.get('candidates', [])
                    all_candidate_addresses.extend(candidates)
            
            # Also include legacy candidate_addresses
            if getattr(election, 'candidate_addresses', None):
                all_candidate_addresses.extend(election.candidate_addresses)

            # Remove duplicates
            all_candidate_addresses = list(set(all_candidate_addresses))

            try:
                chain = ElectionChainService()
                tx_hash = chain.register_election(
                    election_id=db_election.id,
                    start_time=start_unix,
                    end_time=end_unix,
                    org_id=org.id,
                    candidate_addresses=all_candidate_addresses,
                )
                # Store the transaction hash
                db_election.tx_hash = tx_hash
                self.db.commit()
                self.db.refresh(db_election)
                logging.info(f"Election {db_election.id} registered on-chain with tx: {tx_hash}")
            except Exception as chain_error:
                logging.error(f"Failed to register election {db_election.id} on-chain: {chain_error}")
                # Don't fail the election creation if chain registration fails
                # The election is still created in the database
            return db_election
        except Exception as e:
            logging.error(f"Error in ElectionService.create_election: {e}")
            raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Internal server error: {e}")

    def get_election(self, user, election_id: int) -> Election:
        """Get an election by ID. Super admin or org admin can do this."""
        from models.candidate_list import CandidateList
        from sqlalchemy import select
        from models.candidate import Candidate, candidate_list_candidates
        
        self.validate_election_access(user, election_id)
        election = self.db.query(Election).filter_by(id=election_id).first()
        if not election:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Election not found")
        
        # Load candidate lists with their candidates
        candidate_lists = self.db.query(CandidateList).filter_by(election_id=election_id).all()
        
        # For each candidate list, load its candidates
        for cl in candidate_lists:
            # Get candidates for this list
            assoc_query = select(candidate_list_candidates).where(
                candidate_list_candidates.c.candidate_list_id == cl.id
            )
            associations = self.db.execute(assoc_query).all()
            
            candidate_ids = [assoc.candidate_id for assoc in associations]
            if candidate_ids:
                candidates = self.db.query(Candidate).filter(Candidate.id.in_(candidate_ids)).all()
                # Add candidates info to the list as dictionaries
                candidates_data = [
                    {
                        "id": c.id,
                        "eth_address": c.onchain_address,
                        "person_name": f"{c.person.first_name} {c.person.last_name}" if c.person else "Unknown"
                    }
                    for c in candidates
                ]
                # Assign directly to avoid ORM trying to serialize
                setattr(cl, '_candidates_data', candidates_data)
            else:
                setattr(cl, '_candidates_data', [])
            
            # Store candidates for response serialization
            cl._serialized_candidates = getattr(cl, '_candidates_data', [])
        
        election.candidate_lists = candidate_lists
        
        return election

    def get_elections(self, user, skip: int = 0, limit: int = 10):
        """Get all elections with pagination. Only super admin can do this."""
        print(f"DEBUG: get_elections called with user: {user}")
        print(f"DEBUG: user type: {type(user)}")
        if isinstance(user, dict):
            print(f"DEBUG: user keys: {user.keys()}")
        self.validate_super_admin(user)
        return self.db.query(Election).offset(skip).limit(limit).all()

    def update_election(self, user, election_id: int, election: ElectionUpdate) -> Election:
        """Update an election. Only super admin can do this.
        Can edit: title, description, start_time, end_time, and candidate_addresses.
        Only allowed before the election starts.
        """
        self.validate_super_admin(user)
        db_election = self.get_election(user, election_id)
        
        # Check if election has already started
        now = datetime.now(timezone.utc)
        if db_election.start_time and db_election.start_time <= now:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot edit election after it has started"
            )
        
        update_data = election.dict(exclude_unset=True)
        
        # Fields that can be edited
        allowed_fields = {'title', 'description', 'start_time', 'end_time'}
        
        # Check for disallowed fields (excluding candidate_addresses which is handled separately)
        disallowed_fields = set(update_data.keys()) - allowed_fields - {'candidate_addresses', 'candidate_lists', 'organization_id'}
        if disallowed_fields:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot edit fields: {', '.join(disallowed_fields)}"
            )
        
        # Update database fields
        for field in allowed_fields:
            if field in update_data:
                setattr(db_election, field, update_data[field])
        
        # Validate times if both are being updated
        if 'start_time' in update_data or 'end_time' in update_data:
            new_start_time = update_data.get('start_time', db_election.start_time)
            new_end_time = update_data.get('end_time', db_election.end_time)
            
            if new_start_time and new_end_time:
                if new_start_time >= new_end_time:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Start time must be before end time"
                    )
                if new_start_time <= now:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="Start time must be in the future"
                    )
        
        self.db.commit()
        self.db.refresh(db_election)
        
        # Update on-chain if election was registered on-chain and we're updating times or candidates
        if db_election.tx_hash and (update_data.get('start_time') or update_data.get('end_time') or update_data.get('candidate_addresses')):
            try:
                from models.candidate_list import CandidateList
                from models.candidate import Candidate, candidate_list_candidates
                from sqlalchemy import select
                
                # Get candidate addresses
                candidate_addresses = []
                if update_data.get('candidate_addresses'):
                    candidate_addresses = update_data['candidate_addresses']
                else:
                    # Get current candidate addresses from candidate lists
                    candidate_lists = self.db.query(CandidateList).filter_by(election_id=election_id).all()
                    for cl in candidate_lists:
                        assoc_query = select(candidate_list_candidates).where(
                            candidate_list_candidates.c.candidate_list_id == cl.id
                        )
                        associations = self.db.execute(assoc_query).all()
                        candidate_ids = [assoc.candidate_id for assoc in associations]
                        if candidate_ids:
                            candidates = self.db.query(Candidate).filter(Candidate.id.in_(candidate_ids)).all()
                            candidate_addresses.extend([c.onchain_address for c in candidates if c.onchain_address])
                
                # Remove duplicates
                candidate_addresses = list(set(candidate_addresses))
                
                if not candidate_addresses:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail="At least one candidate address is required"
                    )
                
                # Prepare times
                start_unix = int((update_data.get('start_time') or db_election.start_time).replace(tzinfo=timezone.utc).timestamp())
                end_unix = int((update_data.get('end_time') or db_election.end_time).replace(tzinfo=timezone.utc).timestamp())
                
                # Update on-chain
                chain = ElectionChainService()
                update_tx_hash = chain.update_election(
                    election_id=db_election.id,
                    new_start_time=start_unix,
                    new_end_time=end_unix,
                    candidate_addresses=candidate_addresses,
                )
                logging.info(f"Election {db_election.id} updated on-chain with tx: {update_tx_hash}")
            except Exception as chain_error:
                logging.error(f"Failed to update election {db_election.id} on-chain: {chain_error}")
                # Don't fail the update if chain registration fails, but log it
                # The database update is still committed
        
        return db_election

    def delete_election(self, user, election_id: int) -> bool:
        """Delete an election. Only super admin can do this."""
        self.validate_super_admin(user)
        election = self.db.query(Election).filter_by(id=election_id).first()
        if not election:
            return False
        self.db.delete(election)
        self.db.commit()
        return True 

    