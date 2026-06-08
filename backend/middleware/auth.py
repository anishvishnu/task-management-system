"""
Authentication & Authorization Middleware
Provides JWT verification decorators and role-based access control.
"""

import jwt
import functools
from datetime import datetime, timezone
from flask import request, current_app, g
from .error_handlers import unauthorized_error, forbidden_error
from backend.models import User


def _extract_token() -> str | None:
    """
    Extract JWT from the Authorization header.
    Expected format: 'Bearer <token>'
    """
    auth_header = request.headers.get("Authorization", "")
    if auth_header.startswith("Bearer "):
        return auth_header.split(" ", 1)[1]
    return None


def decode_token(token: str) -> dict:
    """
    Decode and validate a JWT token.
    Raises jwt.ExpiredSignatureError or jwt.InvalidTokenError on failure.
    """
    return jwt.decode(
        token,
        current_app.config["JWT_SECRET_KEY"],
        algorithms=["HS256"],
    )


def jwt_required(f):
    """
    Decorator: Require a valid JWT on the incoming request.
    Sets g.current_user to the authenticated User model instance.
    """
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        token = _extract_token()

        if not token:
            return unauthorized_error("Authentication token is missing.")

        try:
            payload = decode_token(token)
        except jwt.ExpiredSignatureError:
            return unauthorized_error("Token has expired. Please log in again.")
        except jwt.InvalidTokenError:
            return unauthorized_error("Invalid token. Please log in again.")

        # Load user from DB on every request to catch deactivated accounts
        user = User.query.get(payload.get("user_id"))
        if not user or not user.is_active:
            return unauthorized_error("User account not found or deactivated.")

        g.current_user = user
        return f(*args, **kwargs)

    return decorated


def admin_required(f):
    """
    Decorator: Require the authenticated user to have the 'admin' role.
    Must be used AFTER @jwt_required so that g.current_user is set.
    """
    @functools.wraps(f)
    def decorated(*args, **kwargs):
        if not hasattr(g, "current_user"):
            return unauthorized_error("Authentication required.")

        if g.current_user.role != "admin":
            return forbidden_error("Admin privileges required for this action.")

        return f(*args, **kwargs)

    return decorated


def generate_token(user: User) -> str:
    """
    Generate a signed JWT for the given user.
    Payload includes user_id, username, role, and expiry.
    """
    import datetime as dt
    expiry = datetime.now(timezone.utc) + current_app.config["JWT_ACCESS_TOKEN_EXPIRES"]

    payload = {
        "user_id": user.id,
        "username": user.username,
        "role": user.role,
        "exp": expiry,
        "iat": datetime.now(timezone.utc),
    }

    return jwt.encode(
        payload,
        current_app.config["JWT_SECRET_KEY"],
        algorithm="HS256",
    )
