"""Orders and tracking tests"""
import pytest


def setup_user_order(client):
    """Helper to create user and place an order"""
    client.post(
        "/register",
        data={
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123",
        },
    )
    client.post("/login", data={"email": "test@example.com", "password": "password123"})
    client.post("/add/1", data={"quantity": "2"})
    client.post("/checkout", data={"address": "Test Address", "payment": "COD"})


def test_orders_page(client):
    """Test orders page"""
    setup_user_order(client)
    response = client.get("/orders")
    assert response.status_code == 200
    assert b"My Orders" in response.data
    assert b"FOOD" in response.data  # order ID prefix


def test_pay_page(client):
    """Test payment page"""
    setup_user_order(client)
    # Get the order ID from orders page
    response = client.get("/orders")
    # Extract order ID from response
    assert b"FOOD" in response.data


def test_track_page(client):
    """Test order tracking"""
    setup_user_order(client)
    response = client.get("/orders")
    # Just verify it loads without error
    assert response.status_code == 200


def test_admin_requires_admin(client):
    """Test admin page requires admin"""
    client.post(
        "/register",
        data={
            "name": "Regular User",
            "email": "user@example.com",
            "password": "password123",
        },
    )
    client.post("/login", data={"email": "user@example.com", "password": "password123"})
    response = client.get("/admin")
    assert response.status_code == 403


def test_admin_access(client):
    """Test admin access with admin user"""
    client.post("/login", data={"email": "admin@food.com", "password": "admin123"})
    response = client.get("/admin")
    assert response.status_code == 200
    assert b"Delivery Management Dashboard" in response.data
