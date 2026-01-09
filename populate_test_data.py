#!/usr/bin/env python3
"""
Test Data Population Script
===========================

This script populates the database with test data for SIWE authentication testing.
It creates organizations, persons, elections, and voters to enable proper testing.
"""

import os
import sys
from datetime import datetime, timedelta, timezone

# Add the backend directory to the Python path
sys.path.append('backend')

from backend.database import get_db, engine, Base
from backend.models import *
from sqlalchemy.orm import Session

def populate_test_data():
    """Populate the database with test data."""
    
    # Create all tables first
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    
    # Get database session
    db = next(get_db())
    
    try:
        print("Populating test data...")
        
        # 1. Create Organizations
        print("Creating organizations...")
        org1 = Organization(
            name="Test University",
            description="A test university for voting system testing",
            org_address="0x1234567890123456789012345678901234567890",
            is_active=True
        )
        org2 = Organization(
            name="Test Corporation",
            description="A test corporation for voting system testing", 
            org_address="0x9876543210987654321098765432109876543210",
            is_active=True
        )
        db.add(org1)
        db.add(org2)
        db.commit()
        db.refresh(org1)
        db.refresh(org2)
        print(f"Created organizations: {org1.id}, {org2.id}")
        
        # 2. Create Persons
        print("Creating persons...")
        person1 = Person(
            first_name="John",
            last_name="Doe",
            email="john.doe@testuniversity.edu",
            document_id="ID123456789",
            phone_number="+1234567890",
            address="123 Test Street, Test City",
            is_active=True,
            organization_id=org1.id
        )
        person2 = Person(
            first_name="Jane",
            last_name="Smith", 
            email="jane.smith@testcorp.com",
            document_id="ID987654321",
            phone_number="+0987654321",
            address="456 Corporate Ave, Business City",
            is_active=True,
            organization_id=org2.id
        )
        person3 = Person(
            first_name="Alice",
            last_name="Johnson",
            email="alice.johnson@testuniversity.edu", 
            document_id="ID555666777",
            phone_number="+5556667777",
            address="789 University Blvd, Academic City",
            is_active=True,
            organization_id=org1.id
        )
        db.add(person1)
        db.add(person2)
        db.add(person3)
        db.commit()
        db.refresh(person1)
        db.refresh(person2)
        db.refresh(person3)
        print(f"Created persons: {person1.id}, {person2.id}, {person3.id}")
        
        # 3. Create Elections
        print("Creating elections...")
        now = datetime.now(timezone.utc)
        election1 = Election(
            title="Student Council Election 2024",
            description="Election for student council representatives",
            organization_id=org1.id,
            start_time=now - timedelta(days=1),
            end_time=now + timedelta(days=7)
        )
        election2 = Election(
            title="Board of Directors Election 2024",
            description="Election for board of directors",
            organization_id=org2.id,
            start_time=now - timedelta(days=2),
            end_time=now + timedelta(days=5)
        )
        db.add(election1)
        db.add(election2)
        db.commit()
        db.refresh(election1)
        db.refresh(election2)
        print(f"Created elections: {election1.id}, {election2.id}")
        
        # 4. Create Candidates
        print("Creating candidates...")
        candidate1 = Candidate(
            person_id=person1.id,
            election_id=election1.id,
            onchain_address="0x1Be31A94361a391bBaFB2a4CCd704F57dc04d4bb"  # This matches our test address
        )
        candidate2 = Candidate(
            person_id=person3.id,
            election_id=election1.id,
            onchain_address="0x2Cf42B054a492bCbCb5c5Dd715eE825f58dc15d5c"
        )
        candidate3 = Candidate(
            person_id=person2.id,
            election_id=election2.id,
            onchain_address="0x3Dg53C165b5a3cDdCb6d6Ee826gG69gdeE26e6f6d"
        )
        db.add(candidate1)
        db.add(candidate2)
        db.add(candidate3)
        db.commit()
        db.refresh(candidate1)
        db.refresh(candidate2)
        db.refresh(candidate3)
        print(f"Created candidates: {candidate1.id}, {candidate2.id}, {candidate3.id}")
        
        # 5. Create Voters (for SIWE testing)
        print("Creating voters...")
        voter1 = Voter(
            person_id=person1.id,
            election_id=election1.id,
            eth_address="0x1Be31A94361a391bBaFB2a4CCd704F57dc04d4bb",  # This matches our test address
            has_voted=False,
            status="eligible"
        )
        voter2 = Voter(
            person_id=person2.id,
            election_id=election2.id,
            eth_address="0x2Cf42B054a492bCbCb5c5Dd715eE825f58dc15d5c",
            has_voted=False,
            status="eligible"
        )
        voter3 = Voter(
            person_id=person3.id,
            election_id=election1.id,
            eth_address="0x3Dg53C165b5a3cDdCb6d6Ee826gG69gdeE26e6f6d",
            has_voted=False,
            status="eligible"
        )
        db.add(voter1)
        db.add(voter2)
        db.add(voter3)
        db.commit()
        db.refresh(voter1)
        db.refresh(voter2)
        db.refresh(voter3)
        print(f"Created voters: {voter1.id}, {voter2.id}, {voter3.id}")
        
        # 6. Create Users (for authentication)
        print("Creating users...")
        user1 = User(
            email="0x1Be31A94361a391bBaFB2a4CCd704F57dc04d4bb",  # Use eth_address as email for SIWE
            hashed_password="",  # No password for SIWE users
            user_type=UserType.VOTER,
            is_active=True,
            person_id=person1.id
        )
        user2 = User(
            email="0x2Cf42B054a492bCbCb5c5Dd715eE825f58dc15d5c",
            hashed_password="",
            user_type=UserType.VOTER,
            is_active=True,
            person_id=person2.id
        )
        user3 = User(
            email="0x3Dg53C165b5a3cDdCb6d6Ee826gG69gdeE26e6f6d",
            hashed_password="",
            user_type=UserType.VOTER,
            is_active=True,
            person_id=person3.id
        )
        db.add(user1)
        db.add(user2)
        db.add(user3)
        db.commit()
        db.refresh(user1)
        db.refresh(user2)
        db.refresh(user3)
        print(f"Created users: {user1.id}, {user2.id}, {user3.id}")
        
        print("\n" + "="*60)
        print("TEST DATA POPULATION COMPLETED SUCCESSFULLY!")
        print("="*60)
        print(f"Organizations: {org1.name}, {org2.name}")
        print(f"Persons: {person1.first_name} {person1.last_name}, {person2.first_name} {person2.last_name}, {person3.first_name} {person3.last_name}")
        print(f"Elections: {election1.title}, {election2.title}")
        print(f"Candidates: {candidate1.id}, {candidate2.id}, {candidate3.id}")
        print(f"Voters: {voter1.id}, {voter2.id}, {voter3.id}")
        print(f"Users: {user1.id}, {user2.id}, {user3.id}")
        print("\nTest Ethereum Address: 0x1Be31A94361a391bBaFB2a4CCd704F57dc04d4bb")
        print("This address is associated with:")
        print(f"  - Person: {person1.first_name} {person1.last_name}")
        print(f"  - Organization: {org1.name}")
        print(f"  - Election: {election1.title}")
        print(f"  - Voter ID: {voter1.id}")
        print(f"  - User ID: {user1.id}")
        print("="*60)
        
    except Exception as e:
        print(f"Error populating test data: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    populate_test_data()
















