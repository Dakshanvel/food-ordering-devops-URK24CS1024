"""Utility function tests"""
from app.utils import (
    validate_name,
    validate_email,
    validate_password,
    validate_address,
    validate_quantity,
)


def test_validate_name():
    assert validate_name("John Doe") == (True, "")
    assert validate_name("") == (False, "Name is required")
    assert validate_name("  ") == (False, "Name is required")
    assert validate_name("A" * 101) == (False, "Name must be 100 characters or less")


def test_validate_email():
    assert validate_email("test@example.com") == (True, "")
    assert validate_email("user.name@domain.co.uk") == (True, "")
    assert validate_email("") == (False, "Email is required")
    assert validate_email("invalid") == (False, "Invalid email format")
    assert validate_email("no@domain") == (False, "Invalid email format")
    assert validate_email("a" * 256) == (False, "Email must be 255 characters or less")


def test_validate_password():
    assert validate_password("password123") == (True, "")
    assert validate_password("") == (False, "Password is required")
    assert validate_password("short") == (
        False,
        "Password must be at least 8 characters",
    )
    assert validate_password("a" * 129) == (
        False,
        "Password must be 128 characters or less",
    )


def test_validate_address():
    assert validate_address("123 Main St") == (True, "")
    assert validate_address("") == (True, "")
    assert validate_address(None) == (True, "")
    assert validate_address("a" * 501) == (
        False,
        "Address must be 500 characters or less",
    )


def test_validate_quantity():
    assert validate_quantity("1") == (True, "", 1)
    assert validate_quantity("5") == (True, "", 5)
    assert validate_quantity("100") == (True, "", 100)
    assert validate_quantity("0") == (True, "", 0)
    assert validate_quantity("-1") == (False, "Quantity cannot be negative", 0)
    assert validate_quantity("101") == (False, "Quantity cannot exceed 100", 0)
    assert validate_quantity("abc") == (False, "Invalid quantity", 0)
    assert validate_quantity("") == (False, "Invalid quantity", 0)
