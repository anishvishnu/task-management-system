"""
Task Service
Handles business logic for task creation, retrieval, update, and deletion.
Enforces ownership rules: regular users only access their own tasks.
"""

from flask import current_app
from backend.models import db, Task, User


# ── Validation ────────────────────────────────────────────────────────────────

def _validate_task_data(data: dict, partial: bool = False) -> list[str]:
    """
    Validate task payload.
    partial=True skips 'required field' checks (used for PATCH-style updates).
    """
    errors = []
    title = data.get("title")
    status = data.get("status")

    if not partial:
        if not title or not str(title).strip():
            errors.append("Title is required.")

    if title is not None and len(str(title).strip()) > 200:
        errors.append("Title must be 200 characters or fewer.")

    if status is not None and status not in Task.VALID_STATUSES:
        errors.append(
            f"Invalid status. Must be one of: {', '.join(Task.VALID_STATUSES)}."
        )

    return errors


# ── Service functions ─────────────────────────────────────────────────────────

def create_task(data: dict, current_user: User) -> tuple[dict, int]:
    """Create a new task owned by current_user."""
    errors = _validate_task_data(data)
    if errors:
        return {"success": False, "errors": errors}, 400

    task = Task(
        title=data["title"].strip(),
        description=data.get("description", "").strip(),
        status=data.get("status", Task.STATUS_PENDING),
        user_id=current_user.id,
    )

    db.session.add(task)
    db.session.commit()
    current_app.logger.info(f"Task created: id={task.id} by user={current_user.username}")

    return {
        "success": True,
        "message": "Task created successfully.",
        "data": {"task": task.to_dict()},
    }, 201


def get_tasks(current_user: User, page: int = 1, per_page: int = 10,
              status_filter: str = None) -> tuple[dict, int]:
    """
    Retrieve tasks with pagination and optional status filter.
    Admins see all tasks; regular users see only their own.
    """
    query = Task.query

    if current_user.role != "admin":
        query = query.filter_by(user_id=current_user.id)

    if status_filter and status_filter in Task.VALID_STATUSES:
        query = query.filter_by(status=status_filter)

    query = query.order_by(Task.created_at.desc())
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)

    return {
        "success": True,
        "data": {
            "tasks": [t.to_dict() for t in paginated.items],
            "pagination": {
                "total": paginated.total,
                "pages": paginated.pages,
                "page": paginated.page,
                "per_page": paginated.per_page,
                "has_next": paginated.has_next,
                "has_prev": paginated.has_prev,
            },
        },
    }, 200


def get_task(task_id: int, current_user: User) -> tuple[dict, int]:
    """Retrieve a single task. Users can only view their own tasks."""
    task = Task.query.get(task_id)

    if not task:
        return {"success": False, "errors": ["Task not found."]}, 404

    if current_user.role != "admin" and task.user_id != current_user.id:
        return {"success": False, "errors": ["Access denied."]}, 403

    return {"success": True, "data": {"task": task.to_dict()}}, 200


def update_task(task_id: int, data: dict, current_user: User) -> tuple[dict, int]:
    """Update an existing task. Users can only update their own tasks."""
    task = Task.query.get(task_id)

    if not task:
        return {"success": False, "errors": ["Task not found."]}, 404

    if current_user.role != "admin" and task.user_id != current_user.id:
        return {"success": False, "errors": ["Access denied."]}, 403

    errors = _validate_task_data(data, partial=True)
    if errors:
        return {"success": False, "errors": errors}, 400

    # Apply only provided fields
    if "title" in data:
        task.title = data["title"].strip()
    if "description" in data:
        task.description = data["description"].strip()
    if "status" in data:
        task.status = data["status"]

    db.session.commit()
    current_app.logger.info(f"Task updated: id={task.id} by user={current_user.username}")

    return {
        "success": True,
        "message": "Task updated successfully.",
        "data": {"task": task.to_dict()},
    }, 200


def delete_task(task_id: int, current_user: User) -> tuple[dict, int]:
    """Delete a task. Users can only delete their own tasks."""
    task = Task.query.get(task_id)

    if not task:
        return {"success": False, "errors": ["Task not found."]}, 404

    if current_user.role != "admin" and task.user_id != current_user.id:
        return {"success": False, "errors": ["Access denied."]}, 403

    db.session.delete(task)
    db.session.commit()
    current_app.logger.info(f"Task deleted: id={task_id} by user={current_user.username}")

    return {"success": True, "message": "Task deleted successfully."}, 200


# ── Admin-only services ───────────────────────────────────────────────────────

def get_all_users(page: int = 1, per_page: int = 10) -> tuple[dict, int]:
    """Return paginated list of all users (admin only)."""
    paginated = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )

    return {
        "success": True,
        "data": {
            "users": [u.to_dict() for u in paginated.items],
            "pagination": {
                "total": paginated.total,
                "pages": paginated.pages,
                "page": paginated.page,
                "per_page": paginated.per_page,
            },
        },
    }, 200


def toggle_user_active(user_id: int) -> tuple[dict, int]:
    """Activate or deactivate a user account (admin only)."""
    user = User.query.get(user_id)
    if not user:
        return {"success": False, "errors": ["User not found."]}, 404

    user.is_active = not user.is_active
    db.session.commit()

    status = "activated" if user.is_active else "deactivated"
    return {
        "success": True,
        "message": f"User {status} successfully.",
        "data": {"user": user.to_dict()},
    }, 200
