"""
Authentication Service
Handles business logic for user registration and login.
"""

import re
from flask import current_app
from backend.models import db, User
from backend.middleware import generate_token


# ── Validation helpers ────────────────────────────────────────────────────────

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")
USERNAME_REGEX = re.compile(r"^[a-zA-Z0-9_]{3,30}$")


def _validate_registration(data: dict) -> list[str]:
    """Return a list of validation error messages (empty = valid)."""
    errors = []

    username = data.get("username", "").strip()
    email = data.get("email", "").strip()
    password = data.get("password", "")

    if not username:
        errors.append("Username is required.")
    elif not USERNAME_REGEX.match(username):
        errors.append("Username must be 3-30 characters: letters, numbers, underscores only.")

    if not email:
        errors.append("Email is required.")
    elif not EMAIL_REGEX.match(email):
        errors.append("Invalid email address.")

    if not password:
        errors.append("Password is required.")
    elif len(password) < 8:
        errors.append("Password must be at least 8 characters.")
    elif not any(c.isupper() for c in password):
        errors.append("Password must contain at least one uppercase letter.")
    elif not any(c.isdigit() for c in password):
        errors.append("Password must contain at least one digit.")

    return errors


# ── Service functions ─────────────────────────────────────────────────────────

def register_user(data: dict) -> tuple[dict, int]:
    """
    Register a new user.
    Returns (response_dict, http_status_code).
    """
    errors = _validate_registration(data)
    if errors:
        return {"success": False, "errors": errors}, 400

    username = data["username"].strip()
    email = data["email"].strip().lower()
    password = data["password"]
    role = data.get("role", "user")

    # Prevent arbitrary role escalation from request body
    if role not in ("admin", "user"):
        role = "user"

    # Check uniqueness
    if User.query.filter_by(username=username).first():
        return {"success": False, "errors": ["Username already taken."]}, 409

    if User.query.filter_by(email=email).first():
        return {"success": False, "errors": ["Email already registered."]}, 409

    # Create and persist the user
    user = User(username=username, email=email, role=role)
    user.set_password(password)

    db.session.add(user)
    db.session.commit()

    current_app.logger.info(f"New user registered: {username} ({role})")

    return {
        "success": True,
        "message": "Registration successful.",
        "data": {"user": user.to_dict()},
    }, 201


def login_user(data: dict) -> tuple[dict, int]:
    """
    Authenticate a user and return a JWT token.
    Accepts login via username OR email.
    Returns (response_dict, http_status_code).
    """
    identifier = data.get("username") or data.get("email")
    password = data.get("password")

    if not identifier or not password:
        return {
            "success": False,
            "errors": ["Username/email and password are required."],
        }, 400

    # Look up by username first, then email
    user = User.query.filter_by(username=identifier).first()
    if not user:
        user = User.query.filter_by(email=identifier.lower()).first()

    if not user or not user.check_password(password):
        return {
            "success": False,
            "errors": ["Invalid credentials."],
        }, 401

    if not user.is_active:
        return {
            "success": False,
            "errors": ["Account is deactivated. Contact an administrator."],
        }, 403

    token = generate_token(user)
    current_app.logger.info(f"User logged in: {user.username}")

    return {
        "success": True,
        "message": "Login successful.",
        "data": {
            "access_token": token,
            "token_type": "Bearer",
            "user": user.to_dict(),
        },
    }, 200
