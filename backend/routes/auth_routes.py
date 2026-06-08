"""
Authentication Routes
POST /api/v1/register  – Register a new user
POST /api/v1/login     – Authenticate and receive JWT
GET  /api/v1/me        – Get current user profile (protected)
"""

from flask import Blueprint, request, jsonify, g
from backend.services import register_user, login_user
from backend.middleware import jwt_required

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Register a new user.
    ---
    Body: { username, email, password, role? }
    Returns: 201 with user object on success.
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"success": False, "errors": ["Request body must be JSON."]}), 400

    response, status = register_user(data)
    return jsonify(response), status


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Authenticate a user and return a JWT access token.
    ---
    Body: { username|email, password }
    Returns: 200 with access_token and user object on success.
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"success": False, "errors": ["Request body must be JSON."]}), 400

    response, status = login_user(data)
    return jsonify(response), status


@auth_bp.route("/me", methods=["GET"])
@jwt_required
def me():
    """
    Get the currently authenticated user's profile.
    ---
    Requires: Bearer token
    Returns: 200 with user object.
    """
    return jsonify({
        "success": True,
        "data": {"user": g.current_user.to_dict()},
    }), 200
