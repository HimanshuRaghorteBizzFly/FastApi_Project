# FastAPI REST API & Streamlit Developer Hub

A full-stack Python project with a **FastAPI** REST API (MySQL-backed Organizations + in-memory Developers) and a responsive **Streamlit** frontend (`app.py`) for managing Developers.

---

## Dependencies & Setup

### Dependencies
- `fastapi` — Web framework for building the REST API
- `uvicorn` — ASGI server to run FastAPI
- `mysql-connector-python` — MySQL driver for the `fastapi` database
- `streamlit` — Responsive web UI for managing developers
- `requests` — HTTP client used by Streamlit to call FastAPI

### Installation

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

---

## Running the Project

### 1. Start the FastAPI Backend
```powershell
.venv\Scripts\python.exe -m uvicorn main:app --reload
```
- **API Base URL:** `http://127.0.0.1:8000`
- **Swagger UI:** `http://127.0.0.1:8000/docs`

### 2. Start the Streamlit Frontend
```powershell
.venv\Scripts\python.exe -m streamlit run app.py
```
- **Frontend UI:** `http://127.0.0.1:8501`

---

## API Endpoints

### 1. Home

#### `GET /`
Returns a welcome message (`200 OK`).
```bash
curl http://127.0.0.1:8000/
```

---

### 2. Developers (Full CRUD — In-Memory)

#### `GET /developers`
Returns all developers (`200 OK`).
```bash
curl http://127.0.0.1:8000/developers
```

#### `GET /developers/{developer_id}`
Returns a single developer by path parameter (`200 OK` / `404 Not Found`).
```bash
curl http://127.0.0.1:8000/developers/1
```

#### `GET /developer?id={id}`
Returns a single developer by query parameter (`200 OK` / `404 Not Found`).
```bash
curl "http://127.0.0.1:8000/developer?id=2"
```

#### `POST /developers`
Creates a new developer (`201 Created`).
```bash
curl -X POST http://127.0.0.1:8000/developers \
  -H "Content-Type: application/json" \
  -d "{\"salary\":90000,\"role\":\"Cloud Architect\"}"
```

#### `PUT /developers/{developer_id}`
Updates an existing developer (`200 OK` / `404 Not Found`).
```bash
curl -X PUT http://127.0.0.1:8000/developers/1 \
  -H "Content-Type: application/json" \
  -d "{\"salary\":95000,\"role\":\"Senior Python Developer\"}"
```

#### `DELETE /developers/{developer_id}`
Deletes a developer by ID (`200 OK` / `404 Not Found`).
```bash
curl -X DELETE http://127.0.0.1:8000/developers/1
```

---

### 3. Organizations (Full CRUD — MySQL)

#### `GET /organizations`
Fetches all organizations from `fastapi.organizations` (`200 OK`).
```bash
curl http://127.0.0.1:8000/organizations
```

#### `GET /organizations/{organization_id}`
Fetches a single organization by ID (`200 OK` / `404 Not Found`).
```bash
curl http://127.0.0.1:8000/organizations/2
```

#### `POST /organizations`
Creates a new organization in MySQL (`201 Created`).
```bash
curl -X POST http://127.0.0.1:8000/organizations \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"BlueSky Labs\",\"address\":\"78 MG Road, Bengaluru\",\"email\":\"hello@bluesky.dev\"}"
```

#### `PUT /organizations/{organization_id}`
Updates an existing organization in MySQL (`200 OK` / `404 Not Found`).
```bash
curl -X PUT http://127.0.0.1:8000/organizations/2 \
  -H "Content-Type: application/json" \
  -d "{\"name\":\"BlueSky Labs\",\"address\":\"90 MG Road, Bengaluru\",\"email\":\"team@bluesky.dev\"}"
```

#### `DELETE /organizations/{organization_id}`
Deletes an organization by ID (`200 OK` / `404 Not Found`).
```bash
curl -X DELETE http://127.0.0.1:8000/organizations/2
```

---

## Project Files & Functions Overview

### `organization_repo.py` (MySQL Database Layer)
- `get_connection()` — Opens and returns a MySQL connection using `DB_CONFIG`.
- `init_db()` — Creates the `organizations` table (`id`, `name`, `address`, `email`) if it does not exist.
- `get_all_organizations()` — Fetches all rows from `organizations`.
- `get_organization_by_id(organization_id)` — Fetches one organization by `id` (or `None`).
- `create_organization(name, address, email)` — Inserts a new organization and returns the created record.
- `update_organization(organization_id, name, address, email)` — Updates an organization by `id` (or `None`).
- `delete_organization(organization_id)` — Deletes an organization by `id` and returns `True` if removed.

### `developer_service.py` (In-Memory Developer Layer)
- `get_all_developers()` — Returns all developers.
- `get_developer_by_id(developer_id)` — Returns a developer by `id` (or `None`).
- `create_developer(salary, role)` — Adds a new developer with the next available `id`.
- `update_developer(developer_id, salary, role)` — Updates an existing developer (or `None`).
- `delete_developer(developer_id)` — Removes a developer by `id` and returns `True` if removed.

### `main.py` (FastAPI Backend)
- `lifespan(app)` — Runs `init_db()` on startup.
- Developer handlers: `get_developers`, `get_developer_by_id`, `get_developer_by_query`, `add_developer`, `edit_developer`, `remove_developer`.
- Organization handlers: `list_organizations`, `read_organization`, `add_organization`, `edit_organization`, `remove_organization`.

### `app.py` (Streamlit Frontend)
- Responsive **Developer Hub** UI connected to FastAPI via `requests`.
- Includes API health & developer count metrics, search & ID lookup, a responsive table with inline **Update** and **Delete** buttons, and side-by-side **Add** / **Update or Delete** forms.

---

## Data Validation & HTTP Status Codes

### Pydantic Models (`main.py`)
- `DeveloperCreate` / `Developer` — Validates `salary > 0` and non-blank `role` (`2–100` chars); `Developer` adds `id > 0`.
- `OrganizationCreate` / `OrganizationResponse` — Validates `name` (`2–255` chars), `address` (`5–255` chars), and `email` (valid email format, normalized to lowercase), trimming whitespace and rejecting blank values; `OrganizationResponse` adds `id > 0`.

### HTTP Status Codes
- `200 OK` — Successful `GET`, `PUT`, and `DELETE` requests
- `201 Created` — Successful `POST` requests
- `404 Not Found` — Developer or organization ID does not exist
- `422 Unprocessable Entity` — Request fails Pydantic validation
- `500 Internal Server Error` — Database error
