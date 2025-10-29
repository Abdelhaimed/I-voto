"""
Basic setup test to verify the test environment is working correctly.
This test should always pass and helps verify that the test infrastructure is properly configured.
"""

import pytest
import os
from fastapi.testclient import TestClient
from app import app

class TestBasicSetup:
    """Test basic setup and configuration."""
    
    def test_app_creation(self):
        """Test that the FastAPI app can be created."""
        assert app is not None
        assert app.title == "i-voto API"
        assert app.version == "1.0.0"
    
    def test_app_root_endpoint(self, client):
        """Test that the root endpoint is accessible."""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert "message" in data
        assert "version" in data
        assert "status" in data
        assert data["message"] == "Welcome to i-voto API"
        assert data["version"] == "1.0.0"
        assert data["status"] == "operational"
    
    def test_environment_variables(self):
        """Test that required environment variables are set."""
        # These should be set by the test configuration
        assert os.getenv("DATABASE_URL") is not None
        assert "ivoto_test" in os.getenv("DATABASE_URL", "")
    
    def test_pytest_configuration(self):
        """Test that pytest is properly configured."""
        # This test will only run if pytest is properly configured
        assert True
    
    def test_imports(self):
        """Test that all required modules can be imported."""
        try:
            from models.organization import Organization
            from models.election import Election
            from models.vote_token import VoteToken
            from services.organization_service import OrganizationService
            from services.election_service import ElectionService
            from services.vote_token_service import VoteTokenService
            assert True
        except ImportError as e:
            pytest.fail(f"Failed to import required modules: {e}")
    
    def test_database_connection(self, db_session):
        """Test that database connection is working."""
        # This test uses the db_session fixture from conftest.py
        assert db_session is not None
        
        # Test a simple query
        result = db_session.execute("SELECT 1 as test").fetchone()
        assert result[0] == 1
    
    def test_test_client(self, client):
        """Test that the test client is working."""
        assert client is not None
        
        # Test that we can make requests
        response = client.get("/")
        assert response.status_code == 200
    
    def test_fixtures_working(self, super_admin_user, test_organization):
        """Test that test fixtures are working correctly."""
        assert super_admin_user is not None
        assert super_admin_user.user_type.value == "super_admin"
        
        assert test_organization is not None
        assert test_organization.name == "Test Organization"
        assert test_organization.org_address == "0x1234567890123456789012345678901234567890"

