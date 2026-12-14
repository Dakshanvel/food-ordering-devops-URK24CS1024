"""Main routes tests"""
import pytest


def test_home_get(client):
    """Test home page loads"""
    response = client.get("/")
    assert response.status_code == 200
    assert b"Find Your Favourite Food" in response.data


def test_home_search(client):
    """Test home search"""
    response = client.get("/?search=Indian")
    assert response.status_code == 200
    assert b"Spice Garden" in response.data


def test_restaurant_get(client):
    """Test restaurant page loads"""
    response = client.get("/restaurant/1")
    assert response.status_code == 200
    assert b"Spice Garden" in response.data
    assert b"Chicken Biryani" in response.data


def test_restaurant_not_found(client):
    """Test 404 for invalid restaurant"""
    response = client.get("/restaurant/999")
    assert response.status_code == 404


def test_profile_requires_login(client):
    """Test profile requires login"""
    response = client.get("/profile", follow_redirects=True)
    assert response.status_code == 200
    assert b"Login" in response.data


def test_profile_update(client):
    """Test profile update"""
    client.post(
        "/register",
        data={
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123",
        },
    )
    client.post("/login", data={"email": "test@example.com", "password": "password123"})
    response = client.post(
        "/profile",
        data={"name": "Updated Name", "address": "New Address"},
        follow_redirects=True,
    )
    assert b"Profile updated" in response.data
