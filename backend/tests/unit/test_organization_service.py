import pytest
from unittest.mock import Mock, patch
from fastapi import HTTPException, status
from datetime import datetime

from services.organization_service import OrganizationService
from schemas.organization import OrganizationCreate, OrganizationUpdate
from models.organization import Organization
from models.user import UserType

class TestOrganizationService:
    
    @pytest.fixture
    def mock_db_session(self):
        """Create a mock database session."""
        return Mock()
    
    @pytest.fixture
    def organization_service(self, mock_db_session):
        """Create OrganizationService instance with mock database."""
        return OrganizationService(mock_db_session)
    
    @pytest.fixture
    def super_admin_user(self):
        """Create a super admin user mock."""
        user = Mock()
        user.user_type = UserType.SUPER_ADMIN
        return user
    
    @pytest.fixture
    def org_admin_user(self):
        """Create an organization admin user mock."""
        user = Mock()
        user.user_type = UserType.ORG_ADMIN
        user.person = Mock()
        user.person.organization_id = 1
        return user
    
    @pytest.fixture
    def regular_user(self):
        """Create a regular user mock."""
        user = Mock()
        user.user_type = UserType.VOTER
        return user
    
    def test_validate_super_admin_success(self, organization_service, super_admin_user):
        """Test successful super admin validation."""
        # Should not raise any exception
        organization_service.validate_super_admin(super_admin_user)
    
    def test_validate_super_admin_failure_no_user(self, organization_service):
        """Test super admin validation failure with no user."""
        with pytest.raises(HTTPException) as exc_info:
            organization_service.validate_super_admin(None)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "Only super administrators" in exc_info.value.detail
    
    def test_validate_super_admin_failure_wrong_type(self, organization_service, org_admin_user):
        """Test super admin validation failure with wrong user type."""
        with pytest.raises(HTTPException) as exc_info:
            organization_service.validate_super_admin(org_admin_user)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "Only super administrators" in exc_info.value.detail
    
    def test_validate_org_access_super_admin(self, organization_service, super_admin_user):
        """Test organization access validation for super admin."""
        # Should not raise any exception
        organization_service.validate_org_access(super_admin_user, 1)
    
    def test_validate_org_access_org_admin_same_org(self, organization_service, org_admin_user):
        """Test organization access validation for org admin of same organization."""
        # Should not raise any exception
        organization_service.validate_org_access(org_admin_user, 1)
    
    def test_validate_org_access_org_admin_different_org(self, organization_service, org_admin_user):
        """Test organization access validation for org admin of different organization."""
        with pytest.raises(HTTPException) as exc_info:
            organization_service.validate_org_access(org_admin_user, 2)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "You don't have access" in exc_info.value.detail
    
    def test_validate_org_access_no_user(self, organization_service):
        """Test organization access validation with no user."""
        with pytest.raises(HTTPException) as exc_info:
            organization_service.validate_org_access(None, 1)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
        assert "Authentication required" in exc_info.value.detail
    
    @patch('services.organization_service.datetime')
    def test_create_organization_success(self, mock_datetime, organization_service, super_admin_user, mock_db_session):
        """Test successful organization creation."""
        # Setup
        mock_datetime.utcnow.return_value = datetime(2023, 1, 1, 12, 0, 0)
        mock_db_org = Mock()
        mock_db_session.add.return_value = None
        mock_db_session.commit.return_value = None
        mock_db_session.refresh.return_value = None
        
        # Mock the query result
        mock_db_session.query.return_value.filter.return_value.first.return_value = None
        
        organization_data = OrganizationCreate(
            name="Test Org",
            org_address="0x1234567890123456789012345678901234567890",
            description="Test organization"
        )
        
        # Execute
        result = organization_service.create_organization(super_admin_user, organization_data)
        
        # Verify
        mock_db_session.add.assert_called_once()
        mock_db_session.commit.assert_called_once()
        mock_db_session.refresh.assert_called_once()
        assert isinstance(result, Organization)
    
    def test_create_organization_not_super_admin(self, organization_service, org_admin_user):
        """Test organization creation failure for non-super admin."""
        organization_data = OrganizationCreate(
            name="Test Org",
            org_address="0x1234567890123456789012345678901234567890",
            description="Test organization"
        )
        
        with pytest.raises(HTTPException) as exc_info:
            organization_service.create_organization(org_admin_user, organization_data)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
    
    def test_get_organization_success(self, organization_service, super_admin_user, mock_db_session):
        """Test successful organization retrieval."""
        # Setup
        mock_org = Mock()
        mock_db_session.query.return_value.filter.return_value.first.return_value = mock_org
        
        # Execute
        result = organization_service.get_organization(super_admin_user, 1)
        
        # Verify
        assert result == mock_org
        mock_db_session.query.assert_called_once()
    
    def test_get_organizations_success(self, organization_service, super_admin_user, mock_db_session):
        """Test successful organizations list retrieval."""
        # Setup
        mock_orgs = [Mock(), Mock()]
        mock_db_session.query.return_value.offset.return_value.limit.return_value.all.return_value = mock_orgs
        
        # Execute
        result = organization_service.get_organizations(super_admin_user, skip=0, limit=10)
        
        # Verify
        assert result == mock_orgs
        mock_db_session.query.assert_called_once()
    
    def test_get_organizations_not_super_admin(self, organization_service, org_admin_user):
        """Test organizations list retrieval failure for non-super admin."""
        with pytest.raises(HTTPException) as exc_info:
            organization_service.get_organizations(org_admin_user)
        
        assert exc_info.value.status_code == status.HTTP_403_FORBIDDEN
    
    @patch('services.organization_service.datetime')
    def test_update_organization_success(self, mock_datetime, organization_service, super_admin_user, mock_db_session):
        """Test successful organization update."""
        # Setup
        mock_datetime.utcnow.return_value = datetime(2023, 1, 1, 12, 0, 0)
        mock_org = Mock()
        mock_org.id = 1
        mock_org.name = "Old Name"
        mock_db_session.query.return_value.filter.return_value.first.return_value = mock_org
        
        update_data = OrganizationUpdate(name="New Name")
        
        # Execute
        result = organization_service.update_organization(super_admin_user, 1, update_data)
        
        # Verify
        assert result == mock_org
        assert mock_org.name == "New Name"
        mock_db_session.commit.assert_called_once()
        mock_db_session.refresh.assert_called_once()
    
    def test_delete_organization_success(self, organization_service, super_admin_user, mock_db_session):
        """Test successful organization deletion."""
        # Setup
        mock_org = Mock()
        mock_db_session.query.return_value.filter.return_value.first.return_value = mock_org
        
        # Execute
        result = organization_service.delete_organization(super_admin_user, 1)
        
        # Verify
        assert result is True
        mock_db_session.delete.assert_called_once_with(mock_org)
        mock_db_session.commit.assert_called_once()
    
    def test_delete_organization_not_found(self, organization_service, super_admin_user, mock_db_session):
        """Test organization deletion when organization not found."""
        # Setup
        mock_db_session.query.return_value.filter.return_value.first.return_value = None
        
        # Execute
        result = organization_service.delete_organization(super_admin_user, 1)
        
        # Verify
        assert result is False
        mock_db_session.delete.assert_not_called()
    
    def test_get_by_name_success(self, organization_service, mock_db_session):
        """Test successful organization retrieval by name."""
        # Setup
        mock_org = Mock()
        mock_db_session.query.return_value.filter.return_value.first.return_value = mock_org
        
        # Execute
        result = organization_service.get_by_name("Test Org")
        
        # Verify
        assert result == mock_org
        mock_db_session.query.assert_called_once()
    
    def test_get_by_name_not_found(self, organization_service, mock_db_session):
        """Test organization retrieval by name when not found."""
        # Setup
        mock_db_session.query.return_value.filter.return_value.first.return_value = None
        
        # Execute
        result = organization_service.get_by_name("Non-existent Org")
        
        # Verify
        assert result is None
