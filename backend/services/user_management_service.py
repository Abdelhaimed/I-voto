from sqlalchemy.orm import Session
from typing import List, Optional, Dict, Any
from fastapi import HTTPException, status
from models.user import User, UserType
from models.user_address import UserAddress, AddressType
from models.organization import Organization
from models.election import Election
from models.candidate import Candidate
from models.voter import Voter
from models.person import Person
import logging

logger = logging.getLogger(__name__)

class UserManagementService:
    """Service for comprehensive user and address management."""
    
    def __init__(self, db: Session):
        self.db = db
        self.logger = logging.getLogger(__name__)

    def create_user_with_address(
        self, 
        email: str, 
        eth_address: str, 
        user_type: UserType,
        person_id: Optional[int] = None,
        organization_id: Optional[int] = None,
        election_id: Optional[int] = None
    ) -> User:
        """Create a user with their primary MetaMask address."""
        try:
            # Check if person already has a user with the same role and eth_address
            # Allow multiple users per person if they differ by role or eth_address
            if person_id:
                # Check for existing user with same person_id and user_type
                existing_user_same_role = self.db.query(User).filter_by(
                    person_id=person_id,
                    user_type=user_type
                ).first()
                
                if existing_user_same_role:
                    # Check if the eth_address is also the same
                    existing_address = self.db.query(UserAddress).filter_by(
                        user_id=existing_user_same_role.id,
                        eth_address=eth_address,
                        is_active=True
                    ).first()
                    
                    if existing_address:
                        raise HTTPException(
                            status_code=status.HTTP_400_BAD_REQUEST,
                            detail=f"Person already has a {user_type.value} account with this Ethereum address (User ID: {existing_user_same_role.id}). Use a different address or role."
                        )
            
            # Check if email already exists (email should still be unique)
            existing_email = self.db.query(User).filter_by(email=email).first()
            if existing_email:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Email '{email}' is already registered"
                )
            
            # Check if eth_address is already used by another active user
            existing_address = self.db.query(UserAddress).filter_by(
                eth_address=eth_address,
                is_active=True
            ).first()
            
            if existing_address:
                # Check if it's for a different person (not allowed to reuse addresses)
                existing_user = self.db.query(User).filter_by(id=existing_address.user_id).first()
                if existing_user and existing_user.person_id != person_id:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Ethereum address '{eth_address}' is already registered to another person"
                    )
            
            # Create user
            user = User(
                email=email,
                hashed_password="",  # No password for SIWE users
                user_type=user_type,
                person_id=person_id
            )
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)

            # Create primary address
            address_type = self._get_primary_address_type(user_type)
            user_address = UserAddress(
                user_id=user.id,
                eth_address=eth_address,
                address_type=address_type,
                organization_id=organization_id,
                election_id=election_id
            )
            self.db.add(user_address)
            self.db.commit()
            self.db.refresh(user_address)

            logger.info(f"Created user {user.id} with address {eth_address}")
            return user

        except HTTPException:
            # Re-raise HTTPExceptions (like 400 Bad Request) without modification
            self.db.rollback()
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating user: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create user: {str(e)}"
            )

    def add_address_to_user(
        self,
        user_id: int,
        eth_address: str,
        address_type: AddressType,
        organization_id: Optional[int] = None,
        election_id: Optional[int] = None
    ) -> UserAddress:
        """Add a new address to an existing user."""
        try:
            # Check if user exists
            user = self.db.query(User).filter_by(id=user_id).first()
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )

            # Check if address already exists
            existing_address = self.db.query(UserAddress).filter_by(
                eth_address=eth_address,
                is_active=True
            ).first()
            if existing_address:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Address already in use"
                )

            # Create new address
            user_address = UserAddress(
                user_id=user_id,
                eth_address=eth_address,
                address_type=address_type,
                organization_id=organization_id,
                election_id=election_id
            )
            self.db.add(user_address)
            self.db.commit()
            self.db.refresh(user_address)

            logger.info(f"Added address {eth_address} to user {user_id}")
            return user_address

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error adding address: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to add address: {str(e)}"
            )

    def get_user_by_address(self, eth_address: str) -> Optional[User]:
        """Get user by their MetaMask address."""
        user_address = self.db.query(UserAddress).filter_by(
            eth_address=eth_address,
            is_active=True
        ).first()
        
        if user_address:
            return user_address.user
        return None

    def get_user_roles_by_id(self, user_id: int) -> List[str]:
        """Get all roles for a user based on their user ID."""
        user = self.db.query(User).filter_by(id=user_id).first()
        if not user:
            return ["voter"]  # Default role
        
        roles = []
        
        # Add base user type role
        if user.user_type == UserType.SUPER_ADMIN:
            roles.append("super_admin")
        elif user.user_type == UserType.ORG_ADMIN:
            roles.append("org_admin")
        elif user.user_type == UserType.CANDIDATE:
            roles.append("candidate")
        elif user.user_type == UserType.VOTER:
            roles.append("voter")
        
        # Get additional roles from addresses
        user_addresses = self.db.query(UserAddress).filter_by(
            user_id=user_id,
            is_active=True
        ).all()
        
        for user_address in user_addresses:
            # Add address-specific roles
            if user_address.address_type == AddressType.ADMIN:
                if "org_admin" not in roles:
                    roles.append("org_admin")
            elif user_address.address_type == AddressType.CANDIDATE:
                if "candidate" not in roles:
                    roles.append("candidate")
            elif user_address.address_type == AddressType.VOTER:
                if "voter" not in roles:
                    roles.append("voter")
        
        return roles if roles else ["voter"]

    def get_user_roles_by_address(self, eth_address: str) -> List[str]:
        """Get all roles for a user based on their MetaMask address."""
        roles = []
        
        # Get user addresses
        user_addresses = self.db.query(UserAddress).filter_by(
            eth_address=eth_address,
            is_active=True
        ).all()

        if not user_addresses:
            return ["voter"]  # Default role

        for user_address in user_addresses:
            user = user_address.user
            
            # Add base user type role
            if user.user_type == UserType.SUPER_ADMIN:
                roles.append("super_admin")
            elif user.user_type == UserType.ORG_ADMIN:
                roles.append("org_admin")
            elif user.user_type == UserType.CANDIDATE:
                roles.append("candidate")
            else:
                roles.append("voter")

            # Add specific address type roles
            if user_address.address_type == AddressType.ADMIN:
                roles.append("org_admin")
            elif user_address.address_type == AddressType.CANDIDATE:
                roles.append("candidate")
            elif user_address.address_type == AddressType.VOTER:
                roles.append("voter")

        # Remove duplicates and return
        return list(set(roles))

    def get_user_organizations(self, eth_address: str) -> List[Organization]:
        """Get organizations where user has admin access."""
        user_addresses = self.db.query(UserAddress).filter_by(
            eth_address=eth_address,
            address_type=AddressType.ADMIN,
            is_active=True
        ).all()

        organizations = []
        for user_address in user_addresses:
            if user_address.organization:
                organizations.append(user_address.organization)

        return organizations

    def get_user_elections_as_candidate(self, eth_address: str) -> List[Election]:
        """Get elections where user is a candidate."""
        user_addresses = self.db.query(UserAddress).filter_by(
            eth_address=eth_address,
            address_type=AddressType.CANDIDATE,
            is_active=True
        ).all()

        elections = []
        for user_address in user_addresses:
            if user_address.election:
                elections.append(user_address.election)

        return elections

    def make_user_org_admin(
        self,
        user_id: int,
        organization_id: int,
        admin_address: Optional[str] = None
    ) -> UserAddress:
        """Make a user an admin of a specific organization."""
        try:
            # Check if user exists
            user = self.db.query(User).filter_by(id=user_id).first()
            if not user:
                raise HTTPException(404, "User not found")

            # Check if organization exists
            org = self.db.query(Organization).filter_by(id=organization_id).first()
            if not org:
                raise HTTPException(404, "Organization not found")

            # Use provided address or get user's primary address
            if not admin_address:
                primary_address = self.db.query(UserAddress).filter_by(
                    user_id=user_id,
                    address_type=AddressType.PRIMARY,
                    is_active=True
                ).first()
                if not primary_address:
                    raise HTTPException(400, "User has no primary address")
                admin_address = primary_address.eth_address

            # Create admin address
            admin_user_address = UserAddress(
                user_id=user_id,
                eth_address=admin_address,
                address_type=AddressType.ADMIN,
                organization_id=organization_id
            )
            self.db.add(admin_user_address)
            self.db.commit()
            self.db.refresh(admin_user_address)

            logger.info(f"Made user {user_id} admin of organization {organization_id}")
            return admin_user_address

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error making user org admin: {e}")
            raise HTTPException(500, f"Failed to make user org admin: {str(e)}")

    def make_user_candidate(
        self,
        user_id: int,
        election_id: int,
        candidate_address: Optional[str] = None
    ) -> UserAddress:
        """Make a user a candidate in a specific election."""
        try:
            # Check if user exists
            user = self.db.query(User).filter_by(id=user_id).first()
            if not user:
                raise HTTPException(404, "User not found")

            # Check if election exists
            election = self.db.query(Election).filter_by(id=election_id).first()
            if not election:
                raise HTTPException(404, "Election not found")

            # Use provided address or get user's primary address
            if not candidate_address:
                primary_address = self.db.query(UserAddress).filter_by(
                    user_id=user_id,
                    address_type=AddressType.PRIMARY,
                    is_active=True
                ).first()
                if not primary_address:
                    raise HTTPException(400, "User has no primary address")
                candidate_address = primary_address.eth_address

            # Create candidate address
            candidate_user_address = UserAddress(
                user_id=user_id,
                eth_address=candidate_address,
                address_type=AddressType.CANDIDATE,
                election_id=election_id
            )
            self.db.add(candidate_user_address)
            self.db.commit()
            self.db.refresh(candidate_user_address)

            logger.info(f"Made user {user_id} candidate in election {election_id}")
            return candidate_user_address

        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error making user candidate: {e}")
            raise HTTPException(500, f"Failed to make user candidate: {str(e)}")

    def _get_primary_address_type(self, user_type: UserType) -> AddressType:
        """Get the primary address type based on user type."""
        if user_type == UserType.SUPER_ADMIN:
            return AddressType.PRIMARY
        elif user_type == UserType.ORG_ADMIN:
            return AddressType.ADMIN
        elif user_type == UserType.CANDIDATE:
            return AddressType.CANDIDATE
        else:
            return AddressType.VOTER

    def deactivate_address(self, eth_address: str) -> bool:
        """Deactivate a user address."""
        try:
            user_address = self.db.query(UserAddress).filter_by(
                eth_address=eth_address,
                is_active=True
            ).first()
            
            if user_address:
                user_address.is_active = False
                self.db.commit()
                logger.info(f"Deactivated address {eth_address}")
                return True
            return False

        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deactivating address: {e}")
            raise HTTPException(500, f"Failed to deactivate address: {str(e)}")

    def get_user_addresses(self, user_id: int) -> List[UserAddress]:
        """Get all addresses for a user."""
        return self.db.query(UserAddress).filter_by(
            user_id=user_id,
            is_active=True
        ).all()

    def update_user(self, user_id: int, email: str = None, user_type: UserType = None, is_active: bool = None) -> Optional[User]:
        """Update a user account."""
        try:
            user = self.db.query(User).filter_by(id=user_id).first()
            if not user:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="User not found"
                )
            
            if email is not None:
                user.email = email
            if user_type is not None:
                user.user_type = user_type
            if is_active is not None:
                user.is_active = is_active
            
            self.db.commit()
            self.db.refresh(user)
            logger.info(f"Updated user {user_id}")
            return user
            
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error updating user: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update user: {str(e)}"
            )
    
    def delete_user(self, user_id: int) -> bool:
        """Delete a user and all associated data."""
        try:
            # Find the user
            user = self.db.query(User).filter_by(id=user_id).first()
            if not user:
                return False

            # Delete associated addresses
            self.db.query(UserAddress).filter_by(user_id=user_id).delete()
            
            # Delete the user
            self.db.delete(user)
            self.db.commit()
            
            logger.info(f"Deleted user {user_id}")
            return True

        except Exception as e:
            self.db.rollback()
            logger.error(f"Error deleting user: {e}")
            raise HTTPException(500, f"Failed to delete user: {str(e)}")
    
    def create_voter(
        self,
        person_id: int,
        election_id: int,
        eth_address: Optional[str] = None,
        user_email: Optional[str] = None,
        organization_id: Optional[int] = None
    ) -> Voter:
        """
        Create a voter for a specific election.
        
        This method:
        1. Checks if person exists
        2. Checks if election exists
        3. Creates a User with VOTER type if doesn't exist
        4. Creates a Voter record linked to the election
        5. Adds the voter address to UserAddress
        """
        try:
            # Check if person exists
            person = self.db.query(Person).filter_by(id=person_id).first()
            if not person:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Person with ID {person_id} not found"
                )
            
            # Check if election exists
            election = self.db.query(Election).filter_by(id=election_id).first()
            if not election:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Election with ID {election_id} not found"
                )
            
            # Check if voter already exists for this person in this election
            existing_voter = self.db.query(Voter).filter_by(
                person_id=person_id,
                election_id=election_id
            ).first()
            
            if existing_voter:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Person {person_id} is already a voter in election {election_id}"
                )
            
            # Check if user exists for this person
            user = self.db.query(User).filter_by(person_id=person_id).first()
            
            if not user:
                # Create new user for voter
                if not user_email:
                    user_email = f"{person.email}@voter.local"
                
                user = User(
                    email=user_email,
                    hashed_password="",  # No password for SIWE users
                    user_type=UserType.VOTER,
                    person_id=person_id
                )
                self.db.add(user)
                self.db.commit()
                self.db.refresh(user)
                logger.info(f"Created new user {user.id} for voter")
            
            # Create voter record
            voter = Voter(
                person_id=person_id,
                election_id=election_id,
                eth_address=eth_address,
                has_voted=False,
                status='eligible'
            )
            self.db.add(voter)
            self.db.commit()
            self.db.refresh(voter)
            
            # Add voter address if provided
            if eth_address:
                # Check if address already exists for this user
                existing_address = self.db.query(UserAddress).filter_by(
                    user_id=user.id,
                    eth_address=eth_address,
                    is_active=True
                ).first()
                
                if not existing_address:
                    voter_address = UserAddress(
                        user_id=user.id,
                        eth_address=eth_address,
                        address_type=AddressType.VOTER,
                        election_id=election_id,
                        organization_id=organization_id
                    )
                    self.db.add(voter_address)
                    self.db.commit()
                    logger.info(f"Added voter address {eth_address} to user {user.id}")
            
            logger.info(f"Created voter {voter.id} for person {person_id} in election {election_id}")
            return voter
        
        except HTTPException:
            raise
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error creating voter: {e}")
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create voter: {str(e)}"
            )