"""
Flask Application Factory
Creates and configures the Flask app instance.
"""

import logging
from flask import Flask, jsonify
from flask_cors import CORS

from backend.config import get_config
from backend.models import db
from backend.middleware.error_handlers import register_error_handlers
from backend.routes import auth_bp, tasks_bp, admin_bp


def create_app(config_class=None) -> Flask:
    """
    Application factory pattern.
    Accepts an optional config override (useful for testing).
    """
    app = Flask(__name__, static_folder="../frontend", static_url_path="")

    # ── Configuration ──────────────────────────────────────────────────────────
    cfg = config_class or get_config()
    app.config.from_object(cfg)

    # ── Logging ────────────────────────────────────────────────────────────────
    logging.basicConfig(
        level=logging.DEBUG if app.config.get("DEBUG") else logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    # ── Extensions ─────────────────────────────────────────────────────────────
    db.init_app(app)
    CORS(app, origins=app.config.get("CORS_ORIGINS", "*"))

    # ── Database setup ─────────────────────────────────────────────────────────
    with app.app_context():
        db.create_all()
        _seed_admin(app)

    # ── Blueprints (versioned API) ─────────────────────────────────────────────
    API_PREFIX = "/api/v1"
    app.register_blueprint(auth_bp, url_prefix=API_PREFIX)
    app.register_blueprint(tasks_bp, url_prefix=f"{API_PREFIX}/tasks")
    app.register_blueprint(admin_bp, url_prefix=f"{API_PREFIX}/admin")

    # ── Error handlers ─────────────────────────────────────────────────────────
    register_error_handlers(app)

    # ── Health check ───────────────────────────────────────────────────────────
    @app.route("/api/v1/health")
    def health():
        return jsonify({"status": "ok", "version": "1.0.0"}), 200

    # ── Serve frontend SPA ─────────────────────────────────────────────────────
    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def serve_frontend(path):
        import os
        frontend_path = os.path.join(app.static_folder, "pages")
        file_path = os.path.join(frontend_path, path) if path else ""
        if path and os.path.exists(file_path):
            return app.send_static_file(f"pages/{path}")
        return app.send_static_file("pages/index.html")

    app.logger.info("Flask Task Management System initialized.")
    return app


def _seed_admin(app: Flask) -> None:
    """Create a default admin account if none exists."""
    import os
    from backend.models import User

    admin_username = os.environ.get("ADMIN_USERNAME", "admin")
    admin_email = os.environ.get("ADMIN_EMAIL", "admin@taskmanager.com")
    admin_password = os.environ.get("ADMIN_PASSWORD", "Admin@123")

    if not User.query.filter_by(role="admin").first():
        admin = User(username=admin_username, email=admin_email, role="admin")
        admin.set_password(admin_password)
        db.session.add(admin)
        db.session.commit()
        app.logger.info(
            f"Default admin created: {admin_username} / {admin_password}"
        )
