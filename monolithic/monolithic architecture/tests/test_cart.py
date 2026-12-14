"""Cart and checkout tests"""
import pytest


def setup_user_cart(client):
    """Helper to create user and add item to cart"""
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


def test_add_to_cart(client):
    """Test adding item to cart"""
    setup_user_cart(client)
    response = client.get("/cart")
    assert response.status_code == 200
    assert b"Chicken Biryani" in response.data
    assert b"2" in response.data  # quantity


def test_update_cart_quantity(client):
    """Test updating cart quantity"""
    setup_user_cart(client)
    response = client.post("/cart", data={"qty_1": "5"}, follow_redirects=True)
    assert response.status_code == 200
    assert b"5" in response.data


def test_remove_from_cart(client):
    """Test removing item from cart"""
    setup_user_cart(client)
    response = client.post("/cart", data={"qty_1": "0"}, follow_redirects=True)
    assert response.status_code == 200
    assert b"Chicken Biryani" not in response.data


def test_checkout_requires_login(client):
    """Test checkout requires login"""
    response = client.get("/checkout", follow_redirects=True)
    assert response.status_code == 200
    assert b"Login" in response.data


def test_checkout_empty_cart(client):
    """Test checkout with empty cart"""
    client.post(
        "/register",
        data={
            "name": "Test User",
            "email": "test@example.com",
            "password": "password123",
        },
    )
    client.post("/login", data={"email": "test@example.com", "password": "password123"})
    response = client.get("/checkout", follow_redirects=True)
    assert b"Your cart is empty" in response.data


def test_checkout_success(client):
    """Test successful checkout"""
    setup_user_cart(client)
    response = client.post(
        "/checkout",
        data={"address": "Test Address", "payment": "COD"},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert b"Order" in response.data
    assert b"placed successfully" in response.data
