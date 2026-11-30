# FastAPI REST API (Developers & Organizations)

A simple FastAPI REST API with in-memory developer endpoints and MySQL-backed organization endpoints.

## Dependencies & Setup

### Dependencies
- `fastapi` — Web framework for building the REST API
- `uvicorn` — ASGI server to run the FastAPI app
- `mysql-connector-python` — MySQL driver for connecting to the `fastapi` database

### Installation

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Running the Project

```powershell
.venv\Scripts\uvicorn.exe main:app --reload
```

- **Base URL:** `http://127.0.0.1:8000`
- **Swagger UI:** `http://127.0.0.1:8000/docs`

---

## API Endpoints

### 1. Home

#### `GET /`
Returns a welcome message.

```bash
curl http://127.0.0.1:8000/
```

**Response (`200 OK`):**
```json
{
  "message": "Welcome to FastAPI"
}
```

---

### 2. Developers (In-Memory)

#### `GET /developers`
Returns all developers.

```bash
curl http://127.0.0.1:8000/developers
```

**Response (`200 OK`):**
```json
[
  { "id": 1, "salary": 50000, "role": "Python Developer" },
  { "id": 2, "salary": 65000, "role": "Java Developer" },
  { "id": 3, "salary": 75000, "role": "Full Stack Developer" },
  { "id": 4, "salary": 80000, "role": "Data Engineer" }
]
```

#### `GET /developers/{developer_id}`
Returns a single developer by path parameter (`404` if not found).

```bash
curl http://127.0.0.1:8000/developers/1
```

**Response (`200 OK`):**
```json
{
  "id": 1,
  "salary": 50000,
  "role": "Python Developer"
}
```

#### `GET /developer?id={id}`
Returns a single developer by query parameter (`404` if not found).

```bash
curl "http://127.0.0.1:8000/developer?id=2"
```

**Response (`200 OK`):**
```json
{
  "id": 2,
  "salary": 65000,
  "role": "Java Developer"
}
```

---

### 3. Organizations (MySQL)

#### `GET /organizations`
Fetches all organizations from the `fastapi.organizations` MySQL table.

```bash
curl http://127.0.0.1:8000/organizations
```

**Response (`200 OK`):**
```json
[
  {
    "id": 2,
    "name": "Acme Corp",
    "address": "123 Main St, Delhi",
    "email": "contact@acme.com"
  }
]
```

#### `GET /organizations/{organization_id}`
Fetches a single organization by ID (`404` if not found).

```bash
curl http://127.0.0.1:8000/organizations/2
```

**Response (`200 OK`):**
```json
{
  "id": 2,
  "name": "Acme Corp",
  "address": "123 Main St, Delhi",
  "email": "contact@acme.com"
}
```

#### `POST /organizations`
Creates a new organization in MySQL.

**Request Body:**
```json
{
  "name": "BlueSky Labs",
  "address": "78 MG Road, Bengaluru",
  "email": "hello@bluesky.dev"
}
```

```bash
curl -X POST http://127.0.0.1:8000/organizations \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"BlueSky Labs\",\"address\":\"78 MG Road, Bengaluru\",\"email\":\"hello@bluesky.dev\"}"
```

**Response (`201 Created`):**
```json
{
  "id": 4,
  "name": "BlueSky Labs",
  "address": "78 MG Road, Bengaluru",
  "email": "hello@bluesky.dev"
}
```

#### `DELETE /organizations/{organization_id}`
Deletes an organization by ID (`404` if not found).

```bash
curl -X DELETE http://127.0.0.1:8000/organizations/4
```

**Response (`200 OK`):**
```json
{
  "message": "Organization deleted"
}
```

---

## Functions Overview

### `organization_repo.py` (Database Layer)
- `get_connection()` — Opens and returns a MySQL connection using `DB_CONFIG`.
- `init_db()` — Creates the `organizations` table (`id`, `name`, `address`, `email`) if it does not exist.
- `get_all_organizations()` — Fetches all rows from `organizations` as a list of dicts.
- `get_organization_by_id(organization_id)` — Fetches a single organization by `id` (or `None`).
- `create_organization(name, address, email)` — Inserts a new organization and returns the created record with its generated `id`.
- `delete_organization(organization_id)` — Deletes an organization by `id` and returns `True` if a row was removed.

### `main.py` (API Layer)
- `lifespan(app)` — Runs `init_db()` on server startup.
- `home()` — Handler for `GET /`.
- `get_developers()` — Handler for `GET /developers`.
- `get_developer_by_id(developer_id)` — Handler for `GET /developers/{developer_id}`.
- `get_developer_by_query(id)` — Handler for `GET /developer?id=...`.
- `list_organizations()` — Handler for `GET /organizations`.
- `read_organization(organization_id)` — Handler for `GET /organizations/{organization_id}`.
- `add_organization(org)` — Handler for `POST /organizations` (validates input with `OrganizationCreate`).
- `remove_organization(organization_id)` — Handler for `DELETE /organizations/{organization_id}`.
