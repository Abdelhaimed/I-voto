import pytest
from fastapi.testclient import TestClient
from fastapi import status
from unittest.mock import patch

class TestOrganizationAPI:
    
    def test_create_organization_success(self, client, super_admin_user):
        """Test successful organization creation via API."""
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            response = client.post(
                "/api/organizations/",
                json={
                    "name": "Test Organization",
                    "org_address": "0x1234567890123456789012345678901234567890",
                    "description": "A test organization"
                }
            )
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["name"] == "Test Organization"
            assert data["org_address"] == "0x1234567890123456789012345678901234567890"
            assert data["description"] == "A test organization"
            assert "id" in data
            assert "created_at" in data
    
    def test_create_organization_unauthorized(self, client):
        """Test organization creation without authentication."""
        response = client.post(
            "/api/organizations/",
            json={
                "name": "Test Organization",
                "org_address": "0x1234567890123456789012345678901234567890",
                "description": "A test organization"
            }
        )
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_create_organization_forbidden(self, client, org_admin_user):
        """Test organization creation by non-super admin."""
        with patch('controllers.organization_controller.get_current_user', return_value=org_admin_user):
            response = client.post(
                "/api/organizations/",
                json={
                    "name": "Test Organization",
                    "org_address": "0x1234567890123456789012345678901234567890",
                    "description": "A test organization"
                }
            )
            
            assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_get_organization_success(self, client, super_admin_user, test_organization):
        """Test successful organization retrieval via API."""
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            response = client.get(f"/api/organizations/{test_organization.id}")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["id"] == test_organization.id
            assert data["name"] == test_organization.name
            assert data["org_address"] == test_organization.org_address
    
    def test_get_organization_not_found(self, client, super_admin_user):
        """Test organization retrieval when organization doesn't exist."""
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            response = client.get("/api/organizations/999")
            
            assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_get_organization_unauthorized(self, client, test_organization):
        """Test organization retrieval without authentication."""
        response = client.get(f"/api/organizations/{test_organization.id}")
        
        assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    def test_get_organizations_success(self, client, super_admin_user, test_organization):
        """Test successful organizations list retrieval via API."""
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            response = client.get("/api/organizations/")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert isinstance(data, list)
            assert len(data) >= 1
            assert any(org["id"] == test_organization.id for org in data)
    
    def test_get_organizations_forbidden(self, client, org_admin_user):
        """Test organizations list retrieval by non-super admin."""
        with patch('controllers.organization_controller.get_current_user', return_value=org_admin_user):
            response = client.get("/api/organizations/")
            
            assert response.status_code == status.HTTP_403_FORBIDDEN
    
    def test_update_organization_success(self, client, super_admin_user, test_organization):
        """Test successful organization update via API."""
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            response = client.put(
                f"/api/organizations/{test_organization.id}",
                json={
                    "name": "Updated Organization",
                    "description": "Updated description"
                }
            )
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["name"] == "Updated Organization"
            assert data["description"] == "Updated description"
            assert data["id"] == test_organization.id
    
    def test_update_organization_not_found(self, client, super_admin_user):
        """Test organization update when organization doesn't exist."""
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            response = client.put(
                "/api/organizations/999",
                json={
                    "name": "Updated Organization",
                    "description": "Updated description"
                }
            )
            
            assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_delete_organization_success(self, client, super_admin_user, test_organization):
        """Test successful organization deletion via API."""
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            response = client.delete(f"/api/organizations/{test_organization.id}")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["message"] == "Organization deleted successfully"
    
    def test_delete_organization_not_found(self, client, super_admin_user):
        """Test organization deletion when organization doesn't exist."""
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            response = client.delete("/api/organizations/999")
            
            assert response.status_code == status.HTTP_404_NOT_FOUND
    
    def test_create_organization_validation_error(self, client, super_admin_user):
        """Test organization creation with validation errors."""
        with patch('controllers.organization_controller.get_current_user', return_value=super_admin_user):
            response = client.post(
                "/api/organizations/",
                json={
                    "name": "",  # Empty name should fail validation
                    "org_address": "invalid_address",  # Invalid address format
                    "description": "A test organization"
                }
            )
            
            assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
    
    def test_get_organization_by_org_admin_same_org(self, client, org_admin_user, test_organization):
        """Test organization retrieval by org admin of same organization."""
        with patch('controllers.organization_controller.get_current_user', return_value=org_admin_user):
            response = client.get(f"/api/organizations/{test_organization.id}")
            
            assert response.status_code == status.HTTP_200_OK
            data = response.json()
            assert data["id"] == test_organization.id
    
    def test_get_organization_by_org_admin_different_org(self, client, org_admin_user):
        """Test organization retrieval by org admin of different organization."""
        with patch('controllers.organization_controller.get_current_user', return_value=org_admin_user):
            response = client.get("/api/organizations/999")
            
            assert response.status_code == status.HTTP_403_FORBIDDEN
