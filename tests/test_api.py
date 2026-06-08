"""
Test Suite for Task Management System
Run with: pytest tests/ -v
"""

import pytest
import json

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import create_app
from backend.config import TestingConfig
from backend.models import db, User, Task


# ── Fixtures ──────────────────────────────────────────────────────────────────

@pytest.fixture
def app():
    app = create_app(TestingConfig)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def admin_token(client):
    """Register an admin and return their JWT token."""
    # Admin was auto-seeded by create_app
    res = client.post('/api/v1/login',
        json={"username": "admin", "password": "Admin@123"})
    return res.get_json()["data"]["access_token"]


@pytest.fixture
def user_token(client):
    """Register a regular user and return their JWT token."""
    client.post('/api/v1/register', json={
        "username": "testuser", "email": "test@example.com", "password": "Test@1234"
    })
    res = client.post('/api/v1/login',
        json={"username": "testuser", "password": "Test@1234"})
    return res.get_json()["data"]["access_token"]


def auth_header(token):
    return {"Authorization": f"Bearer {token}"}


# ── Auth Tests ────────────────────────────────────────────────────────────────

class TestAuth:
    def test_register_success(self, client):
        res = client.post('/api/v1/register', json={
            "username": "newuser", "email": "new@example.com", "password": "New@1234"
        })
        assert res.status_code == 201
        data = res.get_json()
        assert data["success"] is True
        assert data["data"]["user"]["username"] == "newuser"

    def test_register_duplicate_username(self, client):
        payload = {"username": "dup", "email": "dup@x.com", "password": "Dup@1234"}
        client.post('/api/v1/register', json=payload)
        res = client.post('/api/v1/register', json=payload)
        assert res.status_code == 409

    def test_register_weak_password(self, client):
        res = client.post('/api/v1/register', json={
            "username": "weak", "email": "weak@x.com", "password": "password"
        })
        assert res.status_code == 400

    def test_login_success(self, client):
        client.post('/api/v1/register', json={
            "username": "loginuser", "email": "login@x.com", "password": "Login@123"
        })
        res = client.post('/api/v1/login', json={"username": "loginuser", "password": "Login@123"})
        assert res.status_code == 200
        data = res.get_json()
        assert "access_token" in data["data"]

    def test_login_wrong_password(self, client):
        res = client.post('/api/v1/login', json={"username": "admin", "password": "wrong"})
        assert res.status_code == 401

    def test_me_endpoint(self, client, user_token):
        res = client.get('/api/v1/me', headers=auth_header(user_token))
        assert res.status_code == 200
        assert res.get_json()["data"]["user"]["username"] == "testuser"

    def test_protected_without_token(self, client):
        res = client.get('/api/v1/me')
        assert res.status_code == 401


# ── Task Tests ────────────────────────────────────────────────────────────────

class TestTasks:
    def test_create_task(self, client, user_token):
        res = client.post('/api/v1/tasks',
            json={"title": "My First Task", "description": "Testing"},
            headers=auth_header(user_token))
        assert res.status_code == 201
        data = res.get_json()
        assert data["data"]["task"]["title"] == "My First Task"
        assert data["data"]["task"]["status"] == "Pending"

    def test_create_task_no_title(self, client, user_token):
        res = client.post('/api/v1/tasks',
            json={"description": "No title"},
            headers=auth_header(user_token))
        assert res.status_code == 400

    def test_get_tasks(self, client, user_token):
        client.post('/api/v1/tasks', json={"title": "Task 1"}, headers=auth_header(user_token))
        client.post('/api/v1/tasks', json={"title": "Task 2"}, headers=auth_header(user_token))
        res = client.get('/api/v1/tasks', headers=auth_header(user_token))
        assert res.status_code == 200
        assert len(res.get_json()["data"]["tasks"]) == 2

    def test_get_single_task(self, client, user_token):
        r = client.post('/api/v1/tasks', json={"title": "Single"}, headers=auth_header(user_token))
        tid = r.get_json()["data"]["task"]["id"]
        res = client.get(f'/api/v1/tasks/{tid}', headers=auth_header(user_token))
        assert res.status_code == 200

    def test_update_task(self, client, user_token):
        r = client.post('/api/v1/tasks', json={"title": "Old"}, headers=auth_header(user_token))
        tid = r.get_json()["data"]["task"]["id"]
        res = client.put(f'/api/v1/tasks/{tid}',
            json={"title": "Updated", "status": "Completed"},
            headers=auth_header(user_token))
        assert res.status_code == 200
        assert res.get_json()["data"]["task"]["status"] == "Completed"

    def test_delete_task(self, client, user_token):
        r = client.post('/api/v1/tasks', json={"title": "Delete me"}, headers=auth_header(user_token))
        tid = r.get_json()["data"]["task"]["id"]
        res = client.delete(f'/api/v1/tasks/{tid}', headers=auth_header(user_token))
        assert res.status_code == 200

    def test_user_cannot_access_other_user_task(self, client, user_token, admin_token):
        # Admin creates a task
        r = client.post('/api/v1/tasks',
            json={"title": "Admin task"},
            headers=auth_header(admin_token))
        tid = r.get_json()["data"]["task"]["id"]
        # Regular user tries to access it
        res = client.get(f'/api/v1/tasks/{tid}', headers=auth_header(user_token))
        assert res.status_code == 403

    def test_invalid_status(self, client, user_token):
        r = client.post('/api/v1/tasks', json={"title": "T"}, headers=auth_header(user_token))
        tid = r.get_json()["data"]["task"]["id"]
        res = client.put(f'/api/v1/tasks/{tid}',
            json={"status": "Invalid Status"},
            headers=auth_header(user_token))
        assert res.status_code == 400


# ── Admin Tests ───────────────────────────────────────────────────────────────

class TestAdmin:
    def test_admin_list_users(self, client, admin_token):
        res = client.get('/api/v1/admin/users', headers=auth_header(admin_token))
        assert res.status_code == 200

    def test_user_cannot_access_admin(self, client, user_token):
        res = client.get('/api/v1/admin/users', headers=auth_header(user_token))
        assert res.status_code == 403

    def test_admin_stats(self, client, admin_token):
        res = client.get('/api/v1/admin/stats', headers=auth_header(admin_token))
        assert res.status_code == 200
        data = res.get_json()["data"]
        assert "users" in data and "tasks" in data

    def test_admin_sees_all_tasks(self, client, admin_token, user_token):
        # User creates a task
        client.post('/api/v1/tasks', json={"title": "User task"}, headers=auth_header(user_token))
        # Admin sees all
        res = client.get('/api/v1/tasks', headers=auth_header(admin_token))
        assert res.status_code == 200
        # Admin should see at least the task above
        assert res.get_json()["data"]["pagination"]["total"] >= 1
