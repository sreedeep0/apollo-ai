# API Reference

Base URL: `http://localhost:8000/api/v1`

---

## Health

### `GET /health`

Returns the service health status.

**Response `200`**

```json
{ "status": "ok", "service": "apollo-ai-api" }
```

### `GET /ready`

Returns readiness including database connectivity.

**Response `200`**

```json
{ "status": "ready", "database": "ok" }
```

---

## Authentication

All auth endpoints accept JSON request bodies and return JSON responses.

### `POST /auth/register`

Create a new user account.

**Request body**

| Field | Type | Constraints |
|---|---|---|
| `email` | string | Valid email, 320 chars max |
| `full_name` | string | 1–200 characters |
| `password` | string | 12–128 characters |

**Response `201`**

```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "email": "user@example.com",
    "full_name": "User Name"
  }
}
```

**Errors**

| Status | Condition |
|---|---|
| `409` | Email already registered |
| `422` | Validation failure (e.g. weak password, missing field) |

### `POST /auth/login`

Authenticate with email and password.

**Request body**

| Field | Type | Constraints |
|---|---|---|
| `email` | string | Valid email |
| `password` | string | 1–128 characters |

**Response `200`**

```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "user": { "id": "uuid", "email": "...", "full_name": "..." }
}
```

**Errors**

| Status | Condition |
|---|---|
| `401` | Invalid email or password |

### `GET /auth/me`

Return the authenticated user's profile.

**Headers**

| Header | Value |
|---|---|
| `Authorization` | `Bearer <token>` |

**Response `200`**

```json
{ "id": "uuid", "email": "user@example.com", "full_name": "User Name" }
```

**Errors**

| Status | Condition |
|---|---|
| `401` | Missing or invalid token |

---

## Workspaces

All workspace endpoints require `Authorization: Bearer <token>`.

### `GET /workspaces`

List workspaces owned by the authenticated user.

**Response `200`**

```json
[
  {
    "id": "uuid",
    "name": "My Project",
    "owner_id": "uuid",
    "created_at": "2026-07-12T12:00:00+00:00",
    "updated_at": "2026-07-12T12:00:00+00:00"
  }
]
```

### `POST /workspaces`

Create a new workspace.

**Request body**

| Field | Type | Constraints |
|---|---|---|
| `name` | string | 1–160 characters |

**Response `201`**

```json
{
  "id": "uuid",
  "name": "My Project",
  "owner_id": "uuid",
  "created_at": "…",
  "updated_at": "…"
}
```

**Errors**

| Status | Condition |
|---|---|
| `422` | Empty or too-long name |

### `GET /workspaces/{workspace_id}`

Retrieve a single workspace.

**Response `200`**

```json
{ "id": "uuid", "name": "My Project", "owner_id": "uuid", "created_at": "…", "updated_at": "…" }
```

**Errors**

| Status | Condition |
|---|---|
| `404` | Workspace not found |
| `403` | Workspace belongs to another user |

### `PUT /workspaces/{workspace_id}`

Update the workspace name.

**Request body**

| Field | Type | Constraints |
|---|---|---|
| `name` | string | 1–160 characters |

**Response `200`** — Updated workspace object.

**Errors**

| Status | Condition |
|---|---|
| `404` | Workspace not found |
| `403` | Workspace belongs to another user |

### `DELETE /workspaces/{workspace_id}`

Delete a workspace and all of its runs.

**Response `204`** — No content.

**Errors**

| Status | Condition |
|---|---|
| `404` | Workspace not found |
| `403` | Workspace belongs to another user |

---

## Runs

All run endpoints require `Authorization: Bearer <token>`.

### `GET /workspaces/{workspace_id}/runs`

List all runs in a workspace, most recent first.

**Response `200`**

```json
[
  {
    "id": "uuid",
    "workspace_id": "uuid",
    "role": "pipeline",
    "objective": "Implement user authentication workflow",
    "status": "queued",
    "result": null,
    "started_at": null,
    "completed_at": null,
    "created_at": "…",
    "updated_at": "…"
  }
]
```

**Errors**

| Status | Condition |
|---|---|
| `404` | Workspace not found |

### `POST /workspaces/{workspace_id}/runs`

Queue a new pipeline run. All seven agents execute in the background; logs are streamed over WebSocket.

**Request body**

| Field | Type | Constraints |
|---|---|---|
| `objective` | string | 1–5000 characters |

**Response `201`**

```json
{
  "id": "uuid",
  "workspace_id": "uuid",
  "role": "pipeline",
  "objective": "Build auth",
  "status": "queued",
  "result": null,
  "started_at": null,
  "completed_at": null,
  "created_at": "…",
  "updated_at": "…"
}
```

**Errors**

| Status | Condition |
|---|---|
| `404` | Workspace not found |
| `422` | Empty objective |

### `GET /runs/{run_id}`

Retrieve a single run.

**Response `200`** — Run object (same shape as above).

**Errors**

| Status | Condition |
|---|---|
| `404` | Run not found |

### `GET /runs/{run_id}/logs`

Retrieve all persisted log entries for a run, in chronological order.

**Response `200`**

```json
[
  {
    "id": "uuid",
    "run_id": "uuid",
    "level": "info",
    "message": "Starting execution: Product Manager",
    "payload": { "step": "agent_start", "agent_name": "Product Manager" },
    "created_at": "…"
  }
]
```

**Errors**

| Status | Condition |
|---|---|
| `404` | Run not found |

---

## WebSocket

### `WS /ws/logs`

Stream live agent execution logs.

**Query parameters**

| Parameter | Type | Description |
|---|---|---|
| `run_id` | string (UUID, optional) | Filter to a single run |
| `token` | string (JWT, optional) | Authentication (not yet enforced) |

**Message format** — Each frame is a JSON object:

```json
{
  "id": "uuid",
  "run_id": "uuid-or-null",
  "agent_role": "product_manager",
  "level": "info",
  "message": "Analyzing objective…",
  "payload": { "step": "agent_progress" },
  "timestamp": "2026-07-12T12:00:00+00:00"
}
```

A `{"type": "heartbeat"}` message is sent every 25 seconds when the log queue is idle.

---

## Demo

### `POST /runs/mock`

Start a demo pipeline without authentication. Auto-creates a default workspace if none exists. Intended for development and demonstration only.

**Response `202`**

```json
{ "status": "accepted", "run_id": "uuid", "message": "Demo pipeline started" }
```
