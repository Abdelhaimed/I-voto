#!/usr/bin/env python3
"""
Ganache Data Seeding Script
Creates users, organizations, and persons based on Ganache accounts
"""
import sys
import os
import requests
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any

# Add the backend directory to the path
sys.path.append('/app')

from database import get_db, engine, Base
from models import *
from models.user import UserType
from models.user_address import AddressType
from services.dual_auth_service import DualAuthService
from services.user_management_service import UserManagementService

# Ganache RPC URL (use Docker network)
GANACHE_RPC_URL = "http://ganache:8545"

def get_ganache_accounts() -> List[str]:
    """Get all accounts from Ganache network."""
    try:
        payload = {
            "jsonrpc": "2.0",
            "method": "eth_accounts",
            "params": [],
            "id": 1
        }
        response = requests.post(GANACHE_RPC_URL, json=payload)
        response.raise_for_status()
        
        data = response.json()
        if 'result' in data:
            return data['result']
        else:
            raise Exception(f"Error getting accounts: {data}")
    except Exception as e:
        print(f"Error connecting to Ganache: {e}")
        return []

def get_contract_owner() -> str:
    """Get the contract owner (first account)."""
    accounts = get_ganache_accounts()
    if accounts:
        return accounts[0]
    return "0xdf6bc60209aebb6da47f3e60a32a6e94405b5d62"  # Fallback

def create_super_admin(db, owner_address: str) -> User:
    """Create super admin user with contract owner address."""
    print(f"🏛️ Creating Super Admin with address: {owner_address}")
    
    # Check if super admin already exists
    existing_user = db.query(User).filter(User.email == f"{owner_address}@contract-owner.local").first()
    if existing_user:
        print(f"✅ Super Admin already exists: ID={existing_user.id}, Email={existing_user.email}")
        return existing_user
    
    auth_service = DualAuthService(db)
    user_mgmt = UserManagementService(db)
    
    # Create super admin user
    user = User(
        email=f"admin@{owner_address[:8]}.com",
        hashed_password="",  # No password for SIWE users
        user_type=UserType.SUPER_ADMIN,
        is_active=True
    )
    
    db.add(user)
    db.commit()
    db.refresh(user)
    
    # Create primary address for super admin
    user_address = UserAddress(
        user_id=user.id,
        eth_address=owner_address,
        address_type=AddressType.PRIMARY,
        is_active=True
    )
    
    db.add(user_address)
    db.commit()
    db.refresh(user_address)
    
    print(f"✅ Super Admin created: ID={user.id}, Email={user.email}")
    return user

def create_organizations(db, accounts: List[str]) -> List[Organization]:
    """Create test organizations."""
    print("🏢 Creating Organizations...")
    
    organizations = []
    
    # Organization 1: University
    org1 = db.query(Organization).filter(Organization.name == "Tech University").first()
    if not org1:
        org1 = Organization(
            name="Tech University",
            description="Leading technology university for blockchain research",
            org_address=accounts[1]  # Second account
        )
        db.add(org1)
    organizations.append(org1)
    
    # Organization 2: Corporation
    org2 = db.query(Organization).filter(Organization.name == "Blockchain Corp").first()
    if not org2:
        org2 = Organization(
            name="Blockchain Corp",
            description="Innovative blockchain solutions company",
            org_address=accounts[2]  # Third account
        )
        db.add(org2)
    organizations.append(org2)
    
    db.commit()
    
    for org in organizations:
        db.refresh(org)
        print(f"✅ Organization: {org.name} (ID: {org.id}, Address: {org.org_address})")
    
    return organizations

def create_persons_and_users(db, organizations: List[Organization], accounts: List[str]) -> Dict[str, Any]:
    """Create persons and users with different roles."""
    print("👥 Creating Persons and Users...")
    
    auth_service = DualAuthService(db)
    user_mgmt = UserManagementService(db)
    
    created_users = {
        'org_admins': [],
        'candidates': [],
        'voters': []
    }
    
    # Person and User data
    person_data = [
        # Organization 1 (Tech University) - accounts 3-7
        {
            'first_name': 'Dr. Sarah', 'last_name': 'Johnson', 'email': 'sarah.johnson@techuni.com',
            'document_id': 'DOC001', 'phone': '+1-555-0101', 'address': '123 University Ave',
            'organization_id': organizations[0].id, 'user_type': UserType.ORG_ADMIN, 'account': accounts[3]
        },
        {
            'first_name': 'Prof. Michael', 'last_name': 'Chen', 'email': 'michael.chen@techuni.com',
            'document_id': 'DOC002', 'phone': '+1-555-0102', 'address': '124 University Ave',
            'organization_id': organizations[0].id, 'user_type': UserType.CANDIDATE, 'account': accounts[4]
        },
        {
            'first_name': 'Dr. Emily', 'last_name': 'Rodriguez', 'email': 'emily.rodriguez@techuni.com',
            'document_id': 'DOC003', 'phone': '+1-555-0103', 'address': '125 University Ave',
            'organization_id': organizations[0].id, 'user_type': UserType.CANDIDATE, 'account': accounts[5]
        },
        {
            'first_name': 'Alex', 'last_name': 'Thompson', 'email': 'alex.thompson@techuni.com',
            'document_id': 'DOC004', 'phone': '+1-555-0104', 'address': '126 University Ave',
            'organization_id': organizations[0].id, 'user_type': UserType.VOTER, 'account': accounts[6]
        },
        {
            'first_name': 'Lisa', 'last_name': 'Wang', 'email': 'lisa.wang@techuni.com',
            'document_id': 'DOC005', 'phone': '+1-555-0105', 'address': '127 University Ave',
            'organization_id': organizations[0].id, 'user_type': UserType.VOTER, 'account': accounts[7]
        },
        
        # Organization 2 (Blockchain Corp) - accounts 8-9
        {
            'first_name': 'James', 'last_name': 'Wilson', 'email': 'james.wilson@blockchain.com',
            'document_id': 'DOC006', 'phone': '+1-555-0201', 'address': '456 Corp Blvd',
            'organization_id': organizations[1].id, 'user_type': UserType.ORG_ADMIN, 'account': accounts[8]
        },
        {
            'first_name': 'Maria', 'last_name': 'Garcia', 'email': 'maria.garcia@blockchain.com',
            'document_id': 'DOC007', 'phone': '+1-555-0202', 'address': '457 Corp Blvd',
            'organization_id': organizations[1].id, 'user_type': UserType.VOTER, 'account': accounts[9]
        }
    ]
    
    for data in person_data:
        # Check if person already exists
        existing_person = db.query(Person).filter(Person.email == data['email']).first()
        if existing_person:
            person = existing_person
            print(f"✅ Person already exists: {data['first_name']} {data['last_name']}")
        else:
            # Create Person
            person = Person(
                first_name=data['first_name'],
                last_name=data['last_name'],
                email=data['email'],
                document_id=data['document_id'],
                phone_number=data['phone'],
                address=data['address'],
                organization_id=data['organization_id']
            )
            db.add(person)
            db.commit()
            db.refresh(person)
            print(f"✅ Person created: {data['first_name']} {data['last_name']}")
        
        # Check if user already exists
        existing_user = db.query(User).filter(User.email == data['email']).first()
        if existing_user:
            user = existing_user
            print(f"✅ User already exists: {data['email']}")
        else:
            # Create User
            user = User(
                email=data['email'],
                hashed_password="",  # No password for SIWE users
                user_type=data['user_type'],
                person_id=person.id,
                is_active=True
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            print(f"✅ User created: {data['email']}")
        
        # Create UserAddress (check for existing)
        existing_address = db.query(UserAddress).filter(
            UserAddress.user_id == user.id,
            UserAddress.eth_address == data['account']
        ).first()
        
        if not existing_address:
            address_type = AddressType.ADMIN if data['user_type'] == UserType.ORG_ADMIN else AddressType.PRIMARY
            user_address = UserAddress(
                user_id=user.id,
                eth_address=data['account'],
                address_type=address_type,
                organization_id=data['organization_id'],
                is_active=True
            )
            db.add(user_address)
            db.commit()
            db.refresh(user_address)
            print(f"✅ UserAddress created: {data['account']} for {data['first_name']} {data['last_name']}")
        else:
            print(f"✅ UserAddress already exists: {data['account']} for {data['first_name']} {data['last_name']}")
        
        # Categorize users
        if data['user_type'] == UserType.ORG_ADMIN:
            created_users['org_admins'].append({
                'user': user, 'person': person, 'address': data['account']
            })
        elif data['user_type'] == UserType.CANDIDATE:
            created_users['candidates'].append({
                'user': user, 'person': person, 'address': data['account']
            })
        elif data['user_type'] == UserType.VOTER:
            created_users['voters'].append({
                'user': user, 'person': person, 'address': data['account']
            })
        
        print(f"✅ {data['user_type'].value}: {data['first_name']} {data['last_name']} ({data['account']})")
    
    return created_users

def create_elections(db, organizations: List[Organization], candidates: List[Dict]) -> List[Election]:
    """Create test elections with candidates."""
    print("🗳️ Creating Elections...")
    
    elections = []
    
    # Election 1: University Student Council
    election1 = Election(
        title="Student Council Election 2024",
        description="Annual election for student council representatives",
        organization_id=organizations[0].id,  # Tech University
        start_time=datetime.now() + timedelta(hours=1),
        end_time=datetime.now() + timedelta(days=7)
    )
    db.add(election1)
    elections.append(election1)
    
    # Election 2: Corporate Board
    election2 = Election(
        title="Board of Directors Election",
        description="Election for corporate board members",
        organization_id=organizations[1].id,  # Blockchain Corp
        start_time=datetime.now() + timedelta(hours=2),
        end_time=datetime.now() + timedelta(days=14)
    )
    db.add(election2)
    elections.append(election2)
    
    db.commit()
    
    for election in elections:
        db.refresh(election)
        print(f"✅ Election created: {election.title} (ID: {election.id})")
    
    # Create candidates for elections
    print("👨‍💼 Creating Candidates...")
    
    # University candidates (first 2 candidates)
    for i, candidate_data in enumerate(candidates[:2]):
        candidate = Candidate(
            election_id=election1.id,
            person_id=candidate_data['person'].id,
            onchain_address=candidate_data['address']  # Use the Ethereum address
        )
        db.add(candidate)
        print(f"✅ Candidate: {candidate_data['person'].first_name} {candidate_data['person'].last_name} for {election1.title}")
    
    db.commit()
    
    return elections

def main():
    """Main seeding function."""
    print("🌱 Starting Ganache Data Seeding...")
    print("=" * 50)
    
    # Get Ganache accounts
    accounts = get_ganache_accounts()
    if not accounts:
        print("❌ Could not connect to Ganache. Please ensure Ganache is running on port 7545")
        return
    
    print(f"📋 Found {len(accounts)} Ganache accounts")
    for i, account in enumerate(accounts):
        print(f"  {i}: {account}")
    
    # Get contract owner
    owner_address = get_contract_owner()
    print(f"🏛️ Contract Owner: {owner_address}")
    
    # Get database session
    db = next(get_db())
    
    try:
        # Create super admin
        super_admin = create_super_admin(db, owner_address)
        
        # Create organizations
        organizations = create_organizations(db, accounts)
        
        # Create persons and users
        created_users = create_persons_and_users(db, organizations, accounts)
        
        # Create elections
        elections = create_elections(db, organizations, created_users['candidates'])
        
        print("\n🎉 Seeding Complete!")
        print("=" * 50)
        print(f"✅ Super Admin: {super_admin.email} ({owner_address})")
        print(f"✅ Organizations: {len(organizations)}")
        print(f"✅ Org Admins: {len(created_users['org_admins'])}")
        print(f"✅ Candidates: {len(created_users['candidates'])}")
        print(f"✅ Voters: {len(created_users['voters'])}")
        print(f"✅ Elections: {len(elections)}")
        
        print("\n📊 Summary by Organization:")
        for org in organizations:
            org_users = [u for u in created_users['org_admins'] + created_users['candidates'] + created_users['voters'] 
                        if u['person'].organization_id == org.id]
            print(f"  {org.name}: {len(org_users)} users")
        
    except Exception as e:
        print(f"❌ Error during seeding: {e}")
        db.rollback()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    main()
