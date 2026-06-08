"""
Entry Point
Run the Flask development server.
For production, use a WSGI server like Gunicorn:
    gunicorn "run:app" --bind 0.0.0.0:5000 --workers 4
"""

import os
from backend.app import create_app

app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_ENV", "development") == "development"

    print(f"""
╔══════════════════════════════════════════════╗
║     Task Management System  v1.0.0           ║
║     Running on http://localhost:{port}          ║
║     API Base: http://localhost:{port}/api/v1/   ║
║     Default Admin: admin / Admin@123          ║
╚══════════════════════════════════════════════╝
    """)

    app.run(host="0.0.0.0", port=port, debug=debug)
