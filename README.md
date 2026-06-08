# TaskFlow — Task Management System

> A production-quality full-stack internship project demonstrating Flask REST API development, JWT authentication, role-based access control, and a clean frontend.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| **Backend** | Python 3.11+, Flask 3.0 |
| **Database** | SQLite (dev) / PostgreSQL (prod) |
| **ORM** | SQLAlchemy via Flask-SQLAlchemy |
| **Auth** | JWT (PyJWT) + Werkzeug password hashing |
| **Frontend** | Vanilla HTML/CSS/JavaScript |
| **Testing** | pytest + pytest-flask |
| **Production** | Gunicorn WSGI server |

---

## Project Structure

```
task_management_system/
├── backend/
│   ├── app.py                 # Flask application factory
│   ├── config/
│   │   └── config.py          # Dev / Test / Prod configs
│   ├── models/
│   │   └── models.py          # User & Task SQLAlchemy models
│   ├── routes/
│   │   ├── auth_routes.py     # /register, /login, /me
│   │   ├── task_routes.py     # /tasks CRUD
│   │   └── admin_routes.py    # /admin/* (admin only)
│   ├── services/
│   │   ├── auth_service.py    # Registration & login business logic
│   │   └── task_service.py    # Task CRUD + admin user management
│   └── middleware/
│       ├── auth.py            # JWT decorators: @jwt_required, @admin_required
│       └── error_handlers.py  # Centralized error responses
├── frontend/
│   ├── pages/
│   │   ├── index.html         # Auth redirect gateway
│   │   ├── login.html         # Sign-in page
│   │   ├── register.html      # Account creation
│   │   ├── dashboard.html     # Stats & recent tasks
│   │   ├── tasks.html         # Full task CRUD UI
│   │   └── admin.html         # Admin console
│   └── static/
│       ├── css/style.css      # Design system (industrial editorial)
│       └── js/api.js          # Shared API client & utilities
├── tests/
│   └── test_api.py            # pytest test suite
├── docs/
│   ├── API_DOCUMENTATION.md   # Endpoint reference
│   ├── postman_collection.json
│   └── schema.sql             # Database schema
├── run.py                     # Entry point
├── seed_data.py               # Sample data seeder
├── requirements.txt
└── .env.example
```

---

## Quick Start

### 1. Clone & Set Up Environment

```bash
git clone <repo-url>
cd task_management_system

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your settings (SECRET_KEY, etc.)
```

### 3. Run the Application

```bash
python run.py
```

The app starts at **http://localhost:5000**

- Frontend: http://localhost:5000
- API Base: http://localhost:5000/api/v1
- Health: http://localhost:5000/api/v1/health

### 4. (Optional) Seed Sample Data

```bash
python seed_data.py
```

### 5. Run Tests

```bash
pytest tests/ -v
```

---

## Default Credentials

| Role | Username | Password |
|------|----------|----------|
| Admin | `admin` | `Admin@123` |

Auto-created on first run. Change via environment variables.

---

## API Overview

```
POST   /api/v1/register           Register new user
POST   /api/v1/login              Login, returns JWT
GET    /api/v1/me                 Get current user profile 🔒

GET    /api/v1/tasks              List tasks (paginated) 🔒
POST   /api/v1/tasks              Create task 🔒
GET    /api/v1/tasks/<id>         Get task 🔒
PUT    /api/v1/tasks/<id>         Update task 🔒
DELETE /api/v1/tasks/<id>         Delete task 🔒

GET    /api/v1/admin/users        List all users 👑
GET    /api/v1/admin/users/<id>   Get user details 👑
POST   /api/v1/admin/users/<id>/toggle  Toggle active 👑
GET    /api/v1/admin/stats        Platform stats 👑

GET    /api/v1/health             Health check
```

🔒 JWT required | 👑 Admin JWT required

See [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) for full details.

---

## Role-Based Access Control

| Action | User | Admin |
|--------|------|-------|
| Create own task | ✅ | ✅ |
| View own tasks | ✅ | ✅ |
| View all tasks | ❌ | ✅ |
| Edit/delete own task | ✅ | ✅ |
| Edit/delete any task | ❌ | ✅ |
| List all users | ❌ | ✅ |
| Toggle user active | ❌ | ✅ |
| Platform stats | ❌ | ✅ |

---

## Security Practices

- **Password hashing** — Werkzeug PBKDF2-SHA256 (never stored plaintext)
- **JWT expiry** — Configurable (default 24h), validated on every request
- **User deactivation** — Checked on every authenticated request
- **Role validation** — Server-side; roles cannot be self-escalated via API
- **Input sanitization** — All user inputs validated and escaped
- **CORS** — Configurable allowed origins
- **Error messages** — Generic auth errors (no username enumeration)

---

## Production Deployment

### With Gunicorn

```bash
FLASK_ENV=production \
SECRET_KEY=<strong-random-key> \
JWT_SECRET_KEY=<different-strong-key> \
DATABASE_URL=postgresql://user:pass@host:5432/taskflow \
gunicorn "run:app" --bind 0.0.0.0:5000 --workers 4
```

### With PostgreSQL

Install the driver and update `.env`:
```bash
pip install psycopg2-binary
# .env:
DATABASE_URL=postgresql://user:password@localhost:5432/taskflow_db
```

---

## Scalability Roadmap

This project is designed as a foundation. Future improvements:

### Performance
- **Redis caching** — Cache task list queries with 5-minute TTL; invalidate on mutation
- **Database indexing** — Add composite indexes for frequent query patterns
- **Connection pooling** — PgBouncer for PostgreSQL in high-concurrency scenarios

### Infrastructure
- **Docker** — `Dockerfile` + `docker-compose.yml` for one-command local setup
- **Load balancing** — Nginx upstream to multiple Gunicorn workers
- **Health checks** — `/api/v1/health` already implemented; extend with DB ping

### Architecture
- **Microservices** — Split auth, tasks, and notifications into separate services
- **Message queues** — RabbitMQ/Kafka for async email notifications (task due soon, assignment)
- **WebSockets** — Real-time task updates via Flask-SocketIO

### Security & Ops
- **Refresh tokens** — Sliding session with short-lived access + long-lived refresh tokens
- **Rate limiting** — Flask-Limiter on auth endpoints to prevent brute force
- **Audit logging** — Append-only log of all mutations per user
- **2FA** — TOTP-based two-factor authentication for admin accounts

---

## Environment Variables Reference

| Variable | Default | Description |
|----------|---------|-------------|
| `FLASK_ENV` | `development` | App environment |
| `SECRET_KEY` | (insecure default) | Flask session secret — **change in prod** |
| `JWT_SECRET_KEY` | (insecure default) | JWT signing secret — **change in prod** |
| `JWT_EXPIRY_HOURS` | `24` | Token validity window |
| `DATABASE_URL` | SQLite file | SQLAlchemy connection string |
| `ADMIN_USERNAME` | `admin` | Seed admin username |
| `ADMIN_EMAIL` | `admin@taskmanager.com` | Seed admin email |
| `ADMIN_PASSWORD` | `Admin@123` | Seed admin password — **change in prod** |
| `CORS_ORIGINS` | `*` | Comma-separated allowed origins |
| `PORT` | `5000` | Server port |

---

## License

MIT — Built as a Backend Developer Internship assignment.
