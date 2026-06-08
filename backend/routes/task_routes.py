"""
Task Routes
GET    /api/v1/tasks         – List tasks (paginated)
POST   /api/v1/tasks         – Create a new task
GET    /api/v1/tasks/<id>    – Get a single task
PUT    /api/v1/tasks/<id>    – Update a task
DELETE /api/v1/tasks/<id>    – Delete a task
"""

from flask import Blueprint, request, jsonify, g
from backend.services import create_task, get_tasks, get_task, update_task, delete_task
from backend.middleware import jwt_required

tasks_bp = Blueprint("tasks", __name__)


@tasks_bp.route("", methods=["GET"])
@jwt_required
def list_tasks():
    """
    Get all tasks accessible to the current user.
    Supports pagination (?page=1&per_page=10) and filtering (?status=Pending).
    Admins see all tasks; regular users see only their own.
    """
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 10, type=int), 100)
    status_filter = request.args.get("status")

    response, status = get_tasks(g.current_user, page, per_page, status_filter)
    return jsonify(response), status


@tasks_bp.route("", methods=["POST"])
@jwt_required
def create():
    """
    Create a new task.
    ---
    Body: { title, description?, status? }
    Returns: 201 with created task.
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"success": False, "errors": ["Request body must be JSON."]}), 400

    response, status = create_task(data, g.current_user)
    return jsonify(response), status


@tasks_bp.route("/<int:task_id>", methods=["GET"])
@jwt_required
def get_one(task_id: int):
    """
    Get a single task by ID.
    Users can only access their own tasks; admins can access any task.
    """
    response, status = get_task(task_id, g.current_user)
    return jsonify(response), status


@tasks_bp.route("/<int:task_id>", methods=["PUT"])
@jwt_required
def update(task_id: int):
    """
    Update a task.
    ---
    Body: { title?, description?, status? }
    Users can only update their own tasks; admins can update any task.
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"success": False, "errors": ["Request body must be JSON."]}), 400

    response, status = update_task(task_id, data, g.current_user)
    return jsonify(response), status


@tasks_bp.route("/<int:task_id>", methods=["DELETE"])
@jwt_required
def delete(task_id: int):
    """
    Delete a task by ID.
    Users can only delete their own tasks; admins can delete any task.
    """
    response, status = delete_task(task_id, g.current_user)
    return jsonify(response), status
