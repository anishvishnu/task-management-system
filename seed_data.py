"""
Sample Data Seeder
Populates the database with realistic test data for development.

Usage:
    python seed_data.py
"""

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

os.environ.setdefault("FLASK_ENV", "development")

from backend.app import create_app
from backend.models import db, User, Task

SAMPLE_USERS = [
    {"username": "alice",   "email": "alice@example.com",   "password": "Alice@123",   "role": "user"},
    {"username": "bob",     "email": "bob@example.com",     "password": "Bob@1234",    "role": "user"},
    {"username": "charlie", "email": "charlie@example.com", "password": "Charlie@123", "role": "user"},
    {"username": "manager", "email": "manager@example.com", "password": "Manager@123", "role": "admin"},
]

SAMPLE_TASKS = [
    # Alice's tasks
    {"title": "Set up CI/CD pipeline",         "description": "Configure GitHub Actions for auto-deploy.",      "status": "Completed",   "owner": "alice"},
    {"title": "Write unit tests for auth",      "description": "Cover register, login, and JWT validation.",    "status": "In Progress", "owner": "alice"},
    {"title": "Add Redis caching layer",        "description": "Cache frequent task queries with TTL of 5min.", "status": "Pending",     "owner": "alice"},
    {"title": "Update API documentation",       "description": "Swagger spec for all /api/v1/ endpoints.",      "status": "Pending",     "owner": "alice"},
    # Bob's tasks
    {"title": "Design new dashboard UI",        "description": "Figma mockups for the redesigned dashboard.",   "status": "In Progress", "owner": "bob"},
    {"title": "Fix mobile responsiveness",      "description": "Auth pages break on screens < 400px.",         "status": "Pending",     "owner": "bob"},
    {"title": "Optimize DB queries",            "description": "N+1 queries on task list endpoint.",            "status": "Completed",   "owner": "bob"},
    # Charlie's tasks
    {"title": "Docker containerization",        "description": "Dockerfile + docker-compose for full stack.",   "status": "Pending",     "owner": "charlie"},
    {"title": "Security audit",                 "description": "Check OWASP top 10 vulnerabilities.",          "status": "In Progress", "owner": "charlie"},
    {"title": "Load testing with Locust",       "description": "Simulate 1000 concurrent users.",              "status": "Pending",     "owner": "charlie"},
    # Manager's tasks
    {"title": "Quarterly review preparation",   "description": "Compile KPIs and team velocity metrics.",      "status": "In Progress", "owner": "manager"},
    {"title": "Onboard new interns",            "description": "Send welcome emails and access credentials.",  "status": "Completed",   "owner": "manager"},
]


def seed():
    app = create_app()

    with app.app_context():
        print("🌱 Seeding database with sample data...")

        created_users = {}
        for ud in SAMPLE_USERS:
            existing = User.query.filter_by(username=ud["username"]).first()
            if existing:
                print(f"  ↷ User '{ud['username']}' already exists, skipping.")
                created_users[ud["username"]] = existing
                continue

            u = User(username=ud["username"], email=ud["email"], role=ud["role"])
            u.set_password(ud["password"])
            db.session.add(u)
            db.session.flush()  # get ID
            created_users[ud["username"]] = u
            print(f"  ✓ Created user: {ud['username']} ({ud['role']})")

        for td in SAMPLE_TASKS:
            owner = created_users.get(td["owner"])
            if not owner:
                continue
            task = Task(
                title=td["title"],
                description=td["description"],
                status=td["status"],
                user_id=owner.id,
            )
            db.session.add(task)
            print(f"  ✓ Created task: '{td['title']}' → {td['owner']}")

        db.session.commit()

        print("\n✅ Seeding complete!")
        print("\nTest Credentials:")
        print("─" * 40)
        print(f"  Admin:   admin / Admin@123")
        print(f"  Manager: manager / Manager@123")
        print(f"  User:    alice / Alice@123")
        print(f"  User:    bob / Bob@1234")
        print(f"  User:    charlie / Charlie@123")
        print("─" * 40)


if __name__ == "__main__":
    seed()
