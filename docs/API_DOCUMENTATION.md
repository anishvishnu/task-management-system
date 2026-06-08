# TaskFlow API Documentation
**Version:** 1.0.0 | **Base URL:** `http://localhost:5000/api/v1`

---

## Authentication

All protected endpoints require a JWT Bearer token:
```
Authorization: Bearer <your_token>
```

---

## Endpoints

### Auth

#### POST `/register`
Register a new user.

**Body:**
```json
{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "John@1234"
}
```
**Response 201:**
```json
{
  "success": true,
  "message": "Registration successful.",
  "data": {
    "user": { "id": 2, "username": "john_doe", "email": "john@example.com", "role": "user", "created_at": "..." }
  }
}
```
**Errors:** `400` validation | `409` username/email taken

---

#### POST `/login`
Authenticate and receive JWT.

**Body:**
```json
{ "username": "john_doe", "password": "John@1234" }
```
**Response 200:**
```json
{
  "success": true,
  "data": {
    "access_token": "eyJ...",
    "token_type": "Bearer",
    "user": { "id": 2, "username": "john_doe", "role": "user", ... }
  }
}
```
**Errors:** `400` missing fields | `401` bad credentials | `403` deactivated account

---

#### GET `/me` 🔒
Get the current user's profile.

**Response 200:**
```json
{ "success": true, "data": { "user": { ... } } }
```

---

### Tasks (all require 🔒 JWT)

#### GET `/tasks`
List tasks. Users see only their own; admins see all.

**Query params:**
| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `page` | int | 1 | Page number |
| `per_page` | int | 10 | Results per page (max 100) |
| `status` | string | — | Filter by `Pending`, `In Progress`, `Completed` |

**Response 200:**
```json
{
  "success": true,
  "data": {
    "tasks": [
      {
        "id": 1, "title": "Task title", "description": "...",
        "status": "Pending", "created_at": "...", "updated_at": "...",
        "user_id": 2, "owner_username": "john_doe"
      }
    ],
    "pagination": { "total": 15, "pages": 2, "page": 1, "per_page": 10, "has_next": true, "has_prev": false }
  }
}
```

---

#### POST `/tasks`
Create a new task (owned by current user).

**Body:**
```json
{
  "title": "Build authentication module",
  "description": "JWT-based login system",
  "status": "Pending"
}
```
**Response 201:** Task object

**Field constraints:**
- `title` — required, max 200 chars
- `status` — one of `Pending`, `In Progress`, `Completed` (default: `Pending`)

---

#### GET `/tasks/<id>`
Get a single task.

- Users: own tasks only (`403` otherwise)
- Admins: any task

**Response 200:** Task object | **404** not found

---

#### PUT `/tasks/<id>`
Update a task (partial updates supported — only send fields to change).

**Body (all optional):**
```json
{
  "title": "Updated title",
  "description": "New description",
  "status": "Completed"
}
```
**Response 200:** Updated task object

---

#### DELETE `/tasks/<id>`
Delete a task.

**Response 200:**
```json
{ "success": true, "message": "Task deleted successfully." }
```

---

### Admin (require 🔒 JWT + admin role)

#### GET `/admin/users`
List all users with pagination.

**Query params:** `page`, `per_page`

---

#### GET `/admin/users/<id>`
Get a specific user with task count.

---

#### POST `/admin/users/<id>/toggle`
Activate or deactivate a user account.

**Response 200:**
```json
{ "success": true, "message": "User deactivated successfully.", "data": { "user": { ... } } }
```

---

#### GET `/admin/stats`
Platform-wide statistics.

**Response 200:**
```json
{
  "success": true,
  "data": {
    "users": { "total": 5 },
    "tasks": { "total": 23, "pending": 8, "in_progress": 7, "completed": 8 }
  }
}
```

---

## Error Response Format

All errors follow a consistent structure:
```json
{
  "success": false,
  "error": {
    "code": 400,
    "message": "Human-readable error message",
    "details": { ... }
  }
}
```

Or for validation arrays:
```json
{
  "success": false,
  "errors": ["Username is required.", "Password must be at least 8 characters."]
}
```

---

## HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | OK |
| 201 | Created |
| 400 | Bad Request / Validation Error |
| 401 | Unauthorized (missing/invalid token) |
| 403 | Forbidden (insufficient permissions) |
| 404 | Not Found |
| 405 | Method Not Allowed |
| 409 | Conflict (duplicate resource) |
| 500 | Internal Server Error |

---

## Task Status Flow

```
Pending ──→ In Progress ──→ Completed
   └────────────────────────────────┘ (can jump directly)
```

---

## Sample Postman Collection

Import the JSON from `docs/postman_collection.json` for a ready-to-use collection of all endpoints.
