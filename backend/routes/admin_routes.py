"""
Admin Routes  (Admin role required for all endpoints)
GET  /api/v1/admin/users           – List all users
GET  /api/v1/admin/users/<id>      – Get a specific user
POST /api/v1/admin/users/<id>/toggle – Toggle user active status
GET  /api/v1/admin/stats           – Platform statistics
"""

from flask import Blueprint, jsonify, g
from backend.services import get_all_users, toggle_user_active
from backend.middleware import jwt_required, admin_required
from backend.models import User, Task

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/users", methods=["GET"])
@jwt_required
@admin_required
def list_users():
    """Return a paginated list of all registered users."""
    from flask import request
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 10, type=int), 100)

    response, status = get_all_users(page, per_page)
    return jsonify(response), status


@admin_bp.route("/users/<int:user_id>", methods=["GET"])
@jwt_required
@admin_required
def get_user(user_id: int):
    """Return details for a specific user including their tasks."""
    user = User.query.get(user_id)
    if not user:
        return jsonify({"success": False, "errors": ["User not found."]}), 404

    user_data = user.to_dict()
    user_data["task_count"] = Task.query.filter_by(user_id=user.id).count()

    return jsonify({"success": True, "data": {"user": user_data}}), 200


@admin_bp.route("/users/<int:user_id>/toggle", methods=["POST"])
@jwt_required
@admin_required
def toggle_user(user_id: int):
    """Activate or deactivate a user account."""
    # Prevent admin from deactivating themselves
    if user_id == g.current_user.id:
        return jsonify({
            "success": False,
            "errors": ["You cannot deactivate your own account."]
        }), 400

    response, status = toggle_user_active(user_id)
    return jsonify(response), status


@admin_bp.route("/stats", methods=["GET"])
@jwt_required
@admin_required
def stats():
    """Return platform-wide statistics."""
    from backend.models import Task

    total_users = User.query.count()
    total_tasks = Task.query.count()
    pending = Task.query.filter_by(status="Pending").count()
    in_progress = Task.query.filter_by(status="In Progress").count()
    completed = Task.query.filter_by(status="Completed").count()

    return jsonify({
        "success": True,
        "data": {
            "users": {"total": total_users},
            "tasks": {
                "total": total_tasks,
                "pending": pending,
                "in_progress": in_progress,
                "completed": completed,
            },
        },
    }), 200
