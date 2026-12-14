"""Utility functions"""
import re


def validate_name(name: str) -> tuple[bool, str]:
    """Validate name field"""
    if not name or not name.strip():
        return False, "Name is required"
    if len(name.strip()) > 100:
        return False, "Name must be 100 characters or less"
    return True, ""


def validate_email(email: str) -> tuple[bool, str]:
    """Validate email field"""
    if not email or not email.strip():
        return False, "Email is required"
    if len(email) > 255:
        return False, "Email must be 255 characters or less"
    email_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(email_pattern, email):
        return False, "Invalid email format"
    return True, ""


def validate_password(password: str) -> tuple[bool, str]:
    """Validate password field"""
    if not password:
        return False, "Password is required"
    if len(password) < 8:
        return False, "Password must be at least 8 characters"
    if len(password) > 128:
        return False, "Password must be 128 characters or less"
    return True, ""


def validate_address(address: str) -> tuple[bool, str]:
    """Validate address field"""
    if address and len(address) > 500:
        return False, "Address must be 500 characters or less"
    return True, ""


def validate_quantity(qty: str) -> tuple[bool, str, int]:
    """Validate quantity field"""
    try:
        qty_int = int(qty)
        if qty_int < 0:
            return False, "Quantity cannot be negative", 0
        if qty_int > 100:
            return False, "Quantity cannot exceed 100", 0
        return True, "", qty_int
    except (ValueError, TypeError):
        return False, "Invalid quantity", 0
