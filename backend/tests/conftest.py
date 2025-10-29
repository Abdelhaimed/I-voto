import pytest
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from unittest.mock import Mock

# Set test database URL
os.environ["DATABASE_URL"] = "postgresql://root:hama123*@test-db:5432/ivoto_test"

from database import Base, get_db
from app import app
from models.user import User, UserType
from models.organization import Organization
from models.person import Person

# Create test database engine
SQLALCHEMY_DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(SQLALCHEMY_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="session")
def db_engine():
    """Create database engine for testing."""
    return engine

@pytest.fixture(scope="function")
def db_session(db_engine):
    """Create a fresh database session for each test."""
    Base.metadata.create_all(bind=db_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=db_engine)

@pytest.fixture(scope="function")
def client(db_session):
    """Create test client with database session override."""
    def override_get_db():
        try:
            yield db_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def super_admin_user(db_session):
    """Create a super admin user for testing."""
    user = User(
        username="superadmin",
        email="superadmin@test.com",
        hashed_password="hashed_password",
        user_type=UserType.SUPER_ADMIN
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def org_admin_user(db_session):
    """Create an organization admin user for testing."""
    # First create an organization
    org = Organization(
        name="Test Organization",
        org_address="0x1234567890123456789012345678901234567890",
        description="Test organization for testing"
    )
    db_session.add(org)
    db_session.commit()
    db_session.refresh(org)
    
    # Create person linked to organization
    person = Person(
        first_name="John",
        last_name="Doe",
        email="johndoe@test.com",
        organization_id=org.id
    )
    db_session.add(person)
    db_session.commit()
    db_session.refresh(person)
    
    # Create user
    user = User(
        username="orgadmin",
        email="orgadmin@test.com",
        hashed_password="hashed_password",
        user_type=UserType.ORG_ADMIN,
        person_id=person.id
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def test_organization(db_session):
    """Create a test organization."""
    org = Organization(
        name="Test Organization",
        org_address="0x1234567890123456789012345678901234567890",
        description="Test organization for testing"
    )
    db_session.add(org)
    db_session.commit()
    db_session.refresh(org)
    return org

@pytest.fixture
def mock_user():
    """Create a mock user for testing."""
    user = Mock()
    user.id = 1
    user.username = "testuser"
    user.email = "test@example.com"
    user.user_type = UserType.SUPER_ADMIN
    return user
