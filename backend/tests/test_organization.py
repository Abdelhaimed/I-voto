import pytest
from fastapi.testclient import TestClient
from app import app

client = TestClient(app)

# Simple test: create and get organization

def test_create_and_get_organization():
    # Create
    response = client.post(
        "/api/organizations/",
        json={
            "name": "Test Org",
            "description": "A test org",
            "contact_email": "test@org.com",
            "contact_phone": "1234567890"
        }
    )
    assert response.status_code == 200
    data = response.json()
    org_id = data["id"]
    assert data["name"] == "Test Org"

    # Get
    get_response = client.get(f"/api/organizations/{org_id}")
    assert get_response.status_code == 200
    get_data = get_response.json()
    assert get_data["name"] == "Test Org" 