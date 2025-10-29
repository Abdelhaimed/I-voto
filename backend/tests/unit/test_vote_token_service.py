import pytest
from unittest.mock import Mock, patch
from fastapi import HTTPException, status
from datetime import datetime, timezone

from services.vote_token_service import VoteTokenService
from models.vote_token import VoteToken
from models.voter import Voter

class TestVoteTokenService:
    
    @pytest.fixture
    def mock_db_session(self):
        """Create a mock database session."""
        return Mock()
    
    @pytest.fixture
    def vote_token_service(self, mock_db_session):
        """Create VoteTokenService instance with mock database."""
        return VoteTokenService(mock_db_session)
    
    @pytest.fixture
    def sample_voter(self):
        """Create a sample voter for testing."""
        voter = Mock()
        voter.id = 1
        voter.election_id = 1
        return voter
    
    @pytest.fixture
    def sample_vote_token(self):
        """Create a sample vote token for testing."""
        token = Mock()
        token.id = 1
        token.voter_id = 1
        token.election_id = 1
        token.token = "test_token_123"
        token.used = False
        token.used_at = None
        return token
    
    def test_generate_token(self, vote_token_service):
        """Test token generation."""
        token1 = vote_token_service._generate_token()
        token2 = vote_token_service._generate_token()
        
        # Tokens should be different and non-empty
        assert token1 != token2
        assert len(token1) > 0
        assert len(token2) > 0
        assert isinstance(token1, str)
        assert isinstance(token2, str)
    
    def test_issue_token_success(self, vote_token_service, sample_voter, mock_db_session):
        """Test successful token issuance."""
        # Setup
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = sample_voter
        mock_db_session.add.return_value = None
        mock_db_session.commit.return_value = None
        mock_db_session.refresh.return_value = None
        
        # Execute
        result = vote_token_service.issue_token(voter_id=1, election_id=1)
        
        # Verify
        mock_db_session.add.assert_called_once()
        mock_db_session.commit.assert_called_once()
        mock_db_session.refresh.assert_called_once()
        assert isinstance(result, VoteToken)
    
    def test_issue_token_voter_not_found(self, vote_token_service, mock_db_session):
        """Test token issuance when voter not found."""
        # Setup
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = None
        
        # Execute & Verify
        with pytest.raises(HTTPException) as exc_info:
            vote_token_service.issue_token(voter_id=1, election_id=1)
        
        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
        assert "Voter not found for this election" in exc_info.value.detail
    
    def test_issue_token_idempotent(self, vote_token_service, sample_voter, sample_vote_token, mock_db_session):
        """Test token issuance is idempotent (returns existing unused token)."""
        # Setup - first query returns voter, second query returns existing token
        mock_db_session.query.return_value.filter_by.return_value.first.side_effect = [sample_voter, sample_vote_token]
        
        # Execute
        result = vote_token_service.issue_token(voter_id=1, election_id=1)
        
        # Verify
        assert result == sample_vote_token
        mock_db_session.add.assert_not_called()
        mock_db_session.commit.assert_not_called()
        mock_db_session.refresh.assert_not_called()
    
    def test_verify_token_success(self, vote_token_service, sample_vote_token, mock_db_session):
        """Test successful token verification."""
        # Setup
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = sample_vote_token
        
        # Execute
        result = vote_token_service.verify_token(election_id=1, token="test_token_123")
        
        # Verify
        assert result == sample_vote_token
        mock_db_session.query.assert_called_once()
    
    def test_verify_token_not_found(self, vote_token_service, mock_db_session):
        """Test token verification when token not found."""
        # Setup
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = None
        
        # Execute
        result = vote_token_service.verify_token(election_id=1, token="invalid_token")
        
        # Verify
        assert result is None
    
    def test_verify_token_already_used(self, vote_token_service, sample_vote_token, mock_db_session):
        """Test token verification when token is already used."""
        # Setup
        sample_vote_token.used = True
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = sample_vote_token
        
        # Execute
        result = vote_token_service.verify_token(election_id=1, token="test_token_123")
        
        # Verify
        assert result is None
    
    @patch('services.vote_token_service.datetime')
    def test_consume_token_success(self, mock_datetime, vote_token_service, sample_vote_token, mock_db_session):
        """Test successful token consumption."""
        # Setup
        mock_datetime.now.return_value = datetime(2023, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = sample_vote_token
        mock_db_session.commit.return_value = None
        mock_db_session.refresh.return_value = None
        
        # Execute
        result = vote_token_service.consume_token(election_id=1, token="test_token_123")
        
        # Verify
        assert result == sample_vote_token
        assert sample_vote_token.used is True
        assert sample_vote_token.used_at == datetime(2023, 1, 1, 12, 0, 0, tzinfo=timezone.utc)
        mock_db_session.commit.assert_called_once()
        mock_db_session.refresh.assert_called_once()
    
    def test_consume_token_not_found(self, vote_token_service, mock_db_session):
        """Test token consumption when token not found."""
        # Setup
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = None
        
        # Execute & Verify
        with pytest.raises(HTTPException) as exc_info:
            vote_token_service.consume_token(election_id=1, token="invalid_token")
        
        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
        assert "Token not found" in exc_info.value.detail
    
    def test_consume_token_already_used(self, vote_token_service, sample_vote_token, mock_db_session):
        """Test token consumption when token is already used."""
        # Setup
        sample_vote_token.used = True
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = sample_vote_token
        
        # Execute & Verify
        with pytest.raises(HTTPException) as exc_info:
            vote_token_service.consume_token(election_id=1, token="test_token_123")
        
        assert exc_info.value.status_code == status.HTTP_400_BAD_REQUEST
        assert "Token already used" in exc_info.value.detail
    
    def test_issue_token_different_election(self, vote_token_service, sample_voter, mock_db_session):
        """Test token issuance for voter in different election."""
        # Setup - voter exists but for different election
        voter_different_election = Mock()
        voter_different_election.id = 1
        voter_different_election.election_id = 2  # Different election
        mock_db_session.query.return_value.filter_by.return_value.first.return_value = voter_different_election
        
        # Execute & Verify
        with pytest.raises(HTTPException) as exc_info:
            vote_token_service.issue_token(voter_id=1, election_id=1)
        
        assert exc_info.value.status_code == status.HTTP_404_NOT_FOUND
        assert "Voter not found for this election" in exc_info.value.detail
