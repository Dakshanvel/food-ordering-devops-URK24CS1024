"""Authentication tests"""
import pytest


def test_register_get(client):
    """Test register page loads"""
    response = client.get("/register")
    assert response.status_code == 200
    assert b"Registration" in response.data


def test_register_post_success(client):
    """Test successful registration"""
    response = client.post(
        "/register",
        data={
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123",
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Registration successful" in response.data


def test_register_post_duplicate_email(client):
    """Test registration with duplicate email"""
    client.post(
        "/register",
        data={
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123",
        },
    )
    response = client.post(
        "/register",
        data={
            "name": "Another User",
            "email": "test@example.com",
            "password": "password123",
        },
    )
    assert b"Email already registered" in response.data


def test_login_get(client):
    """Test login page loads"""
    response = client.get("/login")
    assert response.status_code == 200
    assert b"Login" in response.data


def test_login_post_success(client):
    """Test successful login"""
    client.post(
        "/register",
        data={
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123",
        },
    )
    response = client.post(
        "/login",
        data={"email": "test@example.com", "password": "password123"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Login successful" in response.data


def test_login_post_invalid(client):
    """Test login with invalid credentials"""
    response = client.post(
        "/login", data={"email": "wrong@example.com", "password": "wrongpassword"}
    )
    assert b"Invalid email or password" in response.data


def test_logout(client):
    """Test logout"""
    client.post(
        "/register",
        data={
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123",
        },
    )
    client.post("/login", data={"email": "test@example.com", "password": "password123"})
    response = client.get("/logout", follow_redirects=True)
    assert response.status_code == 200
    assert b"You have been logged out" in response.data
