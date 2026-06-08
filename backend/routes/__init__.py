from .auth_routes import auth_bp
from .task_routes import tasks_bp
from .admin_routes import admin_bp

__all__ = ["auth_bp", "tasks_bp", "admin_bp"]
