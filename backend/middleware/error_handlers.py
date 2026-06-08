"""
Centralized Error Handlers
Provides consistent JSON error responses across the entire API.
"""

from flask import jsonify


def _error_response(status_code: int, message: str, details: dict = None):
    """Build a standardized JSON error response."""
    body = {
        "success": False,
        "error": {
            "code": status_code,
            "message": message,
        }
    }
    if details:
        body["error"]["details"] = details

    return jsonify(body), status_code


# ── Named helpers for common HTTP error codes ─────────────────────────────────

def bad_request_error(message: str = "Bad request.", details: dict = None):
    return _error_response(400, message, details)


def unauthorized_error(message: str = "Authentication required."):
    return _error_response(401, message)


def forbidden_error(message: str = "You do not have permission to perform this action."):
    return _error_response(403, message)


def not_found_error(message: str = "Resource not found."):
    return _error_response(404, message)


def conflict_error(message: str = "Resource already exists."):
    return _error_response(409, message)


def internal_error(message: str = "An internal server error occurred."):
    return _error_response(500, message)


# ── Flask app-level error handler registration ────────────────────────────────

def register_error_handlers(app):
    """Attach global Flask error handlers to the app."""

    @app.errorhandler(400)
    def handle_400(e):
        return bad_request_error(str(e))

    @app.errorhandler(401)
    def handle_401(e):
        return unauthorized_error(str(e))

    @app.errorhandler(403)
    def handle_403(e):
        return forbidden_error(str(e))

    @app.errorhandler(404)
    def handle_404(e):
        return not_found_error("The requested endpoint does not exist.")

    @app.errorhandler(405)
    def handle_405(e):
        return _error_response(405, "HTTP method not allowed on this endpoint.")

    @app.errorhandler(500)
    def handle_500(e):
        app.logger.error(f"Internal server error: {e}")
        return internal_error()
