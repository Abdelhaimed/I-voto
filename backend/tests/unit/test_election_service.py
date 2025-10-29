import pytest
from unittest.mock import Mock, patch
from fastapi import HTTPException, status
from datetime import datetime, timezone

from services.election_service import ElectionService
from schemas.election import ElectionCreate, ElectionUpdate
from models.election import Election
from models.organization import Organization

class TestElectionService:
    
    @pytest.fixture
    def mock_db_session(self):
        """Create a mock database session."""
        return Mock()
    
    @pytest.fixture
    def election_service(self, mock_db_session):
        """Create ElectionService instance with mock database."""
        return ElectionService(mock_db_session)
    
    @pytest.fixture
    def sample_election_data(self):
        """Create sample election data for testing."""
        return ElectionCreate(
            title="Test Election",
            description="A test election",
            organization_id=1,
            start_time=datetime(2023, 1, 1, 10, 0, 0, tzinfo=timezone.utc),
            end_time=datetime(2023, 1, 1, 18, 0, 0, tzinfo=timezone.utc)
        )
    
    @pytest.fixture
    def sample_election_data_with_candidates(self):
        """Create sample election data with candidate addresses."""
        return ElectionCreate(
            title="Test Election with Candidates",
            description="A test election with candidates",
            organization_id=1,
            start_time=datetime(2023, 1, 1, 10, 0, 0, tzinfo=timezone.utc),
            end_time=datetime(2023, 1, 1, 18, 0, 0, tzinfo=timezone.utc),
            candidate_addresses=["0x1111111111111111111111111111111111111111", "0x2222222222222222222222222222222222222222"]
        )
    
    @patch('services.election_service.ElectionChainService')
    def test_create_election_success(self, mock_chain_service, election_service, sample_election_data, mock_db_session):
        """Test successful election creation."""
        # Setup
        mock_election = Mock()
        mock_election.id = 1
        mock_election.start_time = sample_election_data.start_time
        mock_election.end_time = sample_election_data.end_time
        mock_db_session.add.return_value = None
        mock_db_session.commit.return_value = None
        mock_db_session.refresh.return_value = None
        
        # Execute
        result = election_service.create_election(sample_election_data)
        
        # Verify
        mock_db_session.add.assert_called_once()
        mock_db_session.commit.assert_called_once()
        mock_db_session.refresh.assert_called_once()
        assert isinstance(result, Election)
    
    @patch('services.election_service.ElectionChainService')
    def test_create_election_with_candidates(self, mock_chain_service, election_service, sample_election_data_with_candidates, mock_db_session):
        """Test election creation with candidate addresses for blockchain registration."""
        # Setup
        mock_election = Mock()
        mock_election.id = 1
        mock_election.start_time = sample_election_data_with_candidates.start_time
        mock_election.end_time = sample_election_data_with_candidates.end_time
        
        mock_org = Mock()
        mock_org.id = 1
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = mock_org
        mock_db_session.add.return_value = None
        mock_db_session.commit.return_value = None
        mock_db_session.refresh.return_value = None
        
        mock_chain_instance = Mock()
        mock_chain_service.return_value = mock_chain_instance
        
        # Execute
        result = election_service.create_election(sample_election_data_with_candidates)
        
        # Verify
        mock_db_session.add.assert_called_once()
        mock_db_session.commit.assert_called_once()
        mock_db_session.refresh.assert_called_once()
        mock_chain_instance.register_election.assert_called_once()
        assert isinstance(result, Election)
    
    @patch('services.election_service.ElectionChainService')
    def test_create_election_organization_not_found(self, mock_chain_service, election_service, sample_election_data_with_candidates, mock_db_session):
        """Test election creation failure when organization not found."""
        # Setup
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = None
        
        # Execute & Verify
        with pytest.raises(HTTPException) as exc_info:
            election_service.create_election(sample_election_data_with_candidates)
        
        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "Organization not found" in exc_info.value.detail
    
    def test_get_election_success(self, election_service, mock_db_session):
        """Test successful election retrieval."""
        # Setup
        mock_election = Mock()
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = mock_election
        
        # Execute
        result = election_service.get_election(1)
        
        # Verify
        assert result == mock_election
        mock_db_session.query.assert_called_once()
    
    def test_get_election_not_found(self, election_service, mock_db_session):
        """Test election retrieval when election not found."""
        # Setup
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = None
        
        # Execute & Verify
        with pytest.raises(HTTPException) as exc_info:
            election_service.get_election(1)
        
        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
        assert "Election not found" in exc_info.value.detail
    
    def test_get_elections_success(self, election_service, mock_db_session):
        """Test successful elections list retrieval."""
        # Setup
        mock_elections = [Mock(), Mock()]
        mock_db_session.query.return_value.offset.return_value.limit.return_value.all.return_value = mock_elections
        
        # Execute
        result = election_service.get_elections(skip=0, limit=10)
        
        # Verify
        assert result == mock_elections
        mock_db_session.query.assert_called_once()
    
    def test_update_election_success(self, election_service, mock_db_session):
        """Test successful election update."""
        # Setup
        mock_election = Mock()
        mock_election.id = 1
        mock_election.title = "Old Title"
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = mock_election
        
        update_data = ElectionUpdate(title="New Title")
        
        # Execute
        result = election_service.update_election(1, update_data)
        
        # Verify
        assert result == mock_election
        assert mock_election.title == "New Title"
        mock_db_session.commit.assert_called_once()
        mock_db_session.refresh.assert_called_once()
    
    def test_update_election_not_found(self, election_service, mock_db_session):
        """Test election update when election not found."""
        # Setup
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = None
        
        # Execute & Verify
        with pytest.raises(HTTPException) as exc_info:
            election_service.update_election(1, ElectionUpdate(title="New Title"))
        
        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
        assert "Election not found" in exc_info.value.detail
    
    def test_delete_election_success(self, election_service, mock_db_session):
        """Test successful election deletion."""
        # Setup
        mock_election = Mock()
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = mock_election
        
        # Execute
        result = election_service.delete_election(1)
        
        # Verify
        assert result is True
        mock_db_session.delete.assert_called_once_with(mock_election)
        mock_db_session.commit.assert_called_once()
    
    def test_delete_election_not_found(self, election_service, mock_db_session):
        """Test election deletion when election not found."""
        # Setup
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = None
        
        # Execute
        result = election_service.delete_election(1)
        
        # Verify
        assert result is False
        mock_db_session.delete.assert_not_called()
    
    def test_create_election_exception_handling(self, election_service, sample_election_data, mock_db_session):
        """Test election creation exception handling."""
        # Setup
        mock_db_session.add.side_effect = Exception("Database error")
        
        # Execute & Verify
        with pytest.raises(HTTPException) as exc_info:
            election_service.create_election(sample_election_data)
        
        assert exc_info.value.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert "Internal server error" in exc_info.value.detail
