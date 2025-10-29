import pytest
from fastapi.testclient import TestClient
from fastapi import status
from unittest.mock import patch, Mock

class TestVoteTokenAPI:
    
    @pytest.fixture
    def sample_voter_data(self, test_organization):
        """Create sample voter data for testing."""
        return {
            "first_name": "John",
            "last_name": "Doe",
            "email": "john.doe@example.com",
            "election_id": 1,
            "organization_id": test_organization.id
        }
    
    @pytest.fixture
    def sample_election_data(self, test_organization):
        """Create sample election data for testing."""
        return {
            "title": "Test Election",
            "description": "A test election",
            "organization_id": test_organization.id,
            "start_time": "2023-01-01T10:00:00Z",
            "end_time": "2023-01-01T18:00:00Z"
        }
    
    def test_issue_vote_token_success(self, client, sample_election_data, sample_voter_data):
        """Test successful vote token issuance via API."""
        # First create an election
        election_response = client.post("/api/elections/", json=sample_election_data)
        assert election_response.status_code == status.HTTP_200_OK
        election_id = election_response.json()["id"]
        
        # Create a voter
        voter_data = sample_voter_data.copy()
        voter_data["election_id"] = election_id
        voter_response = client.post("/api/voters/", json=voter_data)
        assert voter_response.status_code == status.HTTP_200_OK
        voter_id = voter_response.json()["id"]
        
        # Issue vote token
        token_data = {
            "voter_id": voter_id,
            "election_id": election_id
        }
        
        response = client.post("/api/vote-tokens/issue", json=token_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "token" in data
        assert data["voter_id"] == voter_id
        assert data["election_id"] == election_id
        assert data["used"] is False
        assert "issued_at" in data
    
    def test_issue_vote_token_voter_not_found(self, client):
        """Test vote token issuance when voter doesn't exist."""
        token_data = {
            "voter_id": 999,
            "election_id": 1
        }
        
        response = client.post("/api/vote-tokens/issue", json=token_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Voter not found for this election" in response.json()["detail"]
    
    def test_issue_vote_token_idempotent(self, client, sample_election_data, sample_voter_data):
        """Test vote token issuance is idempotent."""
        # First create an election
        election_response = client.post("/api/elections/", json=sample_election_data)
        election_id = election_response.json()["id"]
        
        # Create a voter
        voter_data = sample_voter_data.copy()
        voter_data["election_id"] = election_id
        voter_response = client.post("/api/voters/", json=voter_data)
        voter_id = voter_response.json()["id"]
        
        # Issue vote token first time
        token_data = {
            "voter_id": voter_id,
            "election_id": election_id
        }
        
        response1 = client.post("/api/vote-tokens/issue", json=token_data)
        assert response1.status_code == status.HTTP_200_OK
        token1 = response1.json()["token"]
        
        # Issue vote token second time (should return same token)
        response2 = client.post("/api/vote-tokens/issue", json=token_data)
        assert response2.status_code == status.HTTP_200_OK
        token2 = response2.json()["token"]
        
        assert token1 == token2
    
    def test_verify_vote_token_success(self, client, sample_election_data, sample_voter_data):
        """Test successful vote token verification via API."""
        # First create an election
        election_response = client.post("/api/elections/", json=sample_election_data)
        election_id = election_response.json()["id"]
        
        # Create a voter
        voter_data = sample_voter_data.copy()
        voter_data["election_id"] = election_id
        voter_response = client.post("/api/voters/", json=voter_data)
        voter_id = voter_response.json()["id"]
        
        # Issue vote token
        token_data = {
            "voter_id": voter_id,
            "election_id": election_id
        }
        token_response = client.post("/api/vote-tokens/issue", json=token_data)
        token = token_response.json()["token"]
        
        # Verify token
        verify_data = {
            "election_id": election_id,
            "token": token
        }
        
        response = client.post("/api/vote-tokens/verify", json=verify_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["token"] == token
        assert data["voter_id"] == voter_id
        assert data["election_id"] == election_id
        assert data["used"] is False
    
    def test_verify_vote_token_invalid(self, client):
        """Test vote token verification with invalid token."""
        verify_data = {
            "election_id": 1,
            "token": "invalid_token"
        }
        
        response = client.post("/api/vote-tokens/verify", json=verify_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Token not found" in response.json()["detail"]
    
    def test_verify_vote_token_already_used(self, client, sample_election_data, sample_voter_data):
        """Test vote token verification when token is already used."""
        # First create an election
        election_response = client.post("/api/elections/", json=sample_election_data)
        election_id = election_response.json()["id"]
        
        # Create a voter
        voter_data = sample_voter_data.copy()
        voter_data["election_id"] = election_id
        voter_response = client.post("/api/voters/", json=voter_data)
        voter_id = voter_response.json()["id"]
        
        # Issue vote token
        token_data = {
            "voter_id": voter_id,
            "election_id": election_id
        }
        token_response = client.post("/api/vote-tokens/issue", json=token_data)
        token = token_response.json()["token"]
        
        # Consume token first
        consume_data = {
            "election_id": election_id,
            "token": token
        }
        consume_response = client.post("/api/vote-tokens/consume", json=consume_data)
        assert consume_response.status_code == status.HTTP_200_OK
        
        # Try to verify used token
        verify_data = {
            "election_id": election_id,
            "token": token
        }
        
        response = client.post("/api/vote-tokens/verify", json=verify_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Token not found" in response.json()["detail"]
    
    def test_consume_vote_token_success(self, client, sample_election_data, sample_voter_data):
        """Test successful vote token consumption via API."""
        # First create an election
        election_response = client.post("/api/elections/", json=sample_election_data)
        election_id = election_response.json()["id"]
        
        # Create a voter
        voter_data = sample_voter_data.copy()
        voter_data["election_id"] = election_id
        voter_response = client.post("/api/voters/", json=voter_data)
        voter_id = voter_response.json()["id"]
        
        # Issue vote token
        token_data = {
            "voter_id": voter_id,
            "election_id": election_id
        }
        token_response = client.post("/api/vote-tokens/issue", json=token_data)
        token = token_response.json()["token"]
        
        # Consume token
        consume_data = {
            "election_id": election_id,
            "token": token
        }
        
        response = client.post("/api/vote-tokens/consume", json=consume_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["token"] == token
        assert data["voter_id"] == voter_id
        assert data["election_id"] == election_id
        assert data["used"] is True
        assert "used_at" in data
    
    def test_consume_vote_token_not_found(self, client):
        """Test vote token consumption when token doesn't exist."""
        consume_data = {
            "election_id": 1,
            "token": "non_existent_token"
        }
        
        response = client.post("/api/vote-tokens/consume", json=consume_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "Token not found" in response.json()["detail"]
    
    def test_consume_vote_token_already_used(self, client, sample_election_data, sample_voter_data):
        """Test vote token consumption when token is already used."""
        # First create an election
        election_response = client.post("/api/elections/", json=sample_election_data)
        election_id = election_response.json()["id"]
        
        # Create a voter
        voter_data = sample_voter_data.copy()
        voter_data["election_id"] = election_id
        voter_response = client.post("/api/voters/", json=voter_data)
        voter_id = voter_response.json()["id"]
        
        # Issue vote token
        token_data = {
            "voter_id": voter_id,
            "election_id": election_id
        }
        token_response = client.post("/api/vote-tokens/issue", json=token_data)
        token = token_response.json()["token"]
        
        # Consume token first time
        consume_data = {
            "election_id": election_id,
            "token": token
        }
        first_consume = client.post("/api/vote-tokens/consume", json=consume_data)
        assert first_consume.status_code == status.HTTP_200_OK
        
        # Try to consume token second time
        second_consume = client.post("/api/vote-tokens/consume", json=consume_data)
        
        assert second_consume.status_code == status.HTTP_400_BAD_REQUEST
        assert "Token already used" in second_consume.json()["detail"]
    
    def test_issue_vote_token_validation_error(self, client):
        """Test vote token issuance with validation errors."""
        invalid_data = {
            "voter_id": "invalid_id",  # Invalid voter_id type
            "election_id": "invalid_id"  # Invalid election_id type
        }
        
        response = client.post("/api/vote-tokens/issue", json=invalid_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_verify_vote_token_validation_error(self, client):
        """Test vote token verification with validation errors."""
        invalid_data = {
            "election_id": "invalid_id",  # Invalid election_id type
            "token": 123  # Invalid token type
        }
        
        response = client.post("/api/vote-tokens/verify", json=invalid_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_consume_vote_token_validation_error(self, client):
        """Test vote token consumption with validation errors."""
        invalid_data = {
            "election_id": "invalid_id",  # Invalid election_id type
            "token": 123  # Invalid token type
        }
        
        response = client.post("/api/vote-tokens/consume", json=invalid_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
