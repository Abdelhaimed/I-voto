import pytest
from fastapi.testclient import TestClient
from fastapi import status
from unittest.mock import patch, Mock
from datetime import datetime, timezone

class TestElectionAPI:
    
    @pytest.fixture
    def sample_election_data(self):
        """Create sample election data for testing."""
        return {
            "title": "Test Election",
            "description": "A test election",
            "organization_id": 1,
            "start_time": "2023-01-01T10:00:00Z",
            "end_time": "2023-01-01T18:00:00Z"
        }
    
    @pytest.fixture
    def sample_election_data_with_candidates(self):
        """Create sample election data with candidate addresses."""
        return {
            "title": "Test Election with Candidates",
            "description": "A test election with candidates",
            "organization_id": 1,
            "start_time": "2023-01-01T10:00:00Z",
            "end_time": "2023-01-01T18:00:00Z",
            "candidate_addresses": [
                "0x1111111111111111111111111111111111111111",
                "0x2222222222222222222222222222222222222222"
            ]
        }
    
    def test_create_election_success(self, client, sample_election_data):
        """Test successful election creation via API."""
        response = client.post("/api/elections/", json=sample_election_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["title"] == sample_election_data["title"]
        assert data["description"] == sample_election_data["description"]
        assert data["organization_id"] == sample_election_data["organization_id"]
        assert "id" in data
        assert "created_at" in data
    
    def test_create_election_with_candidates(self, client, sample_election_data_with_candidates):
        """Test election creation with candidate addresses."""
        with patch('services.election_chain_service.ElectionChainService') as mock_chain_service:
            mock_chain_instance = Mock()
            mock_chain_service.return_value = mock_chain_instance
            
            response = client.post("/api/elections/", json=sample_election_data_with_candidates)
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["title"] == sample_election_data_with_candidates["title"]
            # Verify blockchain service was called
            mock_chain_instance.register_election.assert_called_once()
    
    def test_create_election_validation_error(self, client):
        """Test election creation with validation errors."""
        invalid_data = {
            "title": "",  # Empty title should fail validation
            "description": "A test election",
            "organization_id": "invalid_id",  # Invalid organization_id type
            "start_time": "invalid_date",  # Invalid date format
            "end_time": "2023-01-01T18:00:00Z"
        }
        
        response = client.post("/api/elections/", json=invalid_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_get_election_success(self, client, test_organization):
        """Test successful election retrieval via API."""
        # First create an election
        election_data = {
            "title": "Test Election",
            "description": "A test election",
            "organization_id": test_organization.id,
            "start_time": "2023-01-01T10:00:00Z",
            "end_time": "2023-01-01T18:00:00Z"
        }
        
        create_response = client.post("/api/elections/", json=election_data)
        assert create_response.status_code == status.HTTP_200_OK
        election_id = create_response.json()["id"]
        
        # Now get the election
        response = client.get(f"/api/elections/{election_id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == election_id
        assert data["title"] == election_data["title"]
        assert data["organization_id"] == test_organization.id
    
    def test_get_election_not_found(self, client):
        """Test election retrieval when election doesn't exist."""
        response = client.get("/api/elections/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_get_elections_success(self, client, test_organization):
        """Test successful elections list retrieval via API."""
        # Create multiple elections
        election_data1 = {
            "title": "Test Election 1",
            "description": "First test election",
            "organization_id": test_organization.id,
            "start_time": "2023-01-01T10:00:00Z",
            "end_time": "2023-01-01T18:00:00Z"
        }
        
        election_data2 = {
            "title": "Test Election 2",
            "description": "Second test election",
            "organization_id": test_organization.id,
            "start_time": "2023-01-02T10:00:00Z",
            "end_time": "2023-01-02T18:00:00Z"
        }
        
        client.post("/api/elections/", json=election_data1)
        client.post("/api/elections/", json=election_data2)
        
        response = client.get("/api/elections/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)
        assert len(data) >= 2
    
    def test_get_elections_with_pagination(self, client, test_organization):
        """Test elections list retrieval with pagination."""
        # Create multiple elections
        for i in range(5):
            election_data = {
                "title": f"Test Election {i+1}",
                "description": f"Test election {i+1}",
                "organization_id": test_organization.id,
                "start_time": f"2023-01-0{i+1}T10:00:00Z",
                "end_time": f"2023-01-0{i+1}T18:00:00Z"
            }
            client.post("/api/elections/", json=election_data)
        
        # Test pagination
        response = client.get("/api/elections/?skip=0&limit=2")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) <= 2
    
    def test_update_election_success(self, client, test_organization):
        """Test successful election update via API."""
        # First create an election
        election_data = {
            "title": "Original Election",
            "description": "Original description",
            "organization_id": test_organization.id,
            "start_time": "2023-01-01T10:00:00Z",
            "end_time": "2023-01-01T18:00:00Z"
        }
        
        create_response = client.post("/api/elections/", json=election_data)
        election_id = create_response.json()["id"]
        
        # Update the election
        update_data = {
            "title": "Updated Election",
            "description": "Updated description"
        }
        
        response = client.put(f"/api/elections/{election_id}", json=update_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["title"] == update_data["title"]
        assert data["description"] == update_data["description"]
        assert data["id"] == election_id
    
    def test_update_election_not_found(self, client):
        """Test election update when election doesn't exist."""
        update_data = {
            "title": "Updated Election",
            "description": "Updated description"
        }
        
        response = client.put("/api/elections/999", json=update_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_delete_election_success(self, client, test_organization):
        """Test successful election deletion via API."""
        # First create an election
        election_data = {
            "title": "Election to Delete",
            "description": "This election will be deleted",
            "organization_id": test_organization.id,
            "start_time": "2023-01-01T10:00:00Z",
            "end_time": "2023-01-01T18:00:00Z"
        }
        
        create_response = client.post("/api/elections/", json=election_data)
        election_id = create_response.json()["id"]
        
        # Delete the election
        response = client.delete(f"/api/elections/{election_id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["message"] == "Election deleted successfully"
    
    def test_delete_election_not_found(self, client):
        """Test election deletion when election doesn't exist."""
        response = client.delete("/api/elections/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_create_election_organization_not_found(self, client):
        """Test election creation with non-existent organization."""
        election_data = {
            "title": "Test Election",
            "description": "A test election",
            "organization_id": 999,  # Non-existent organization
            "start_time": "2023-01-01T10:00:00Z",
            "end_time": "2023-01-01T18:00:00Z"
        }
        
        with patch('services.election_chain_service.ElectionChainService'):
            response = client.post("/api/elections/", json=election_data)
            
            assert response.status_code == status.HTTP_400_BAD_REQUEST
            assert "Organization not found" in response.json()["detail"]
