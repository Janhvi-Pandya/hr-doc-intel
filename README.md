# HR Document Intelligence Platform

![CI](https://github.com/Janhvi-Pandya/hr-doc-intel/actions/workflows/ci.yml/badge.svg)

An internal platform that lets HR teams upload policy documents and enables employees to search them using natural-language queries powered by semantic embeddings. Access is controlled through JWT-based role-based access control (RBAC).

---

## Architecture

```
┌─────────────┐       ┌──────────────────────────────────────────┐
│   Client     │──────▶│  FastAPI Application                     │
│  (browser /  │       │                                          │
│   curl)      │       │  ┌────────────┐  ┌────────────────────┐  │
└─────────────┘       │  │ Auth Router │  │ Admin Router       │  │
                      │  │ POST /login │  │ POST /users        │  │
                      │  └────────────┘  │ GET  /users         │  │
                      │                  │ POST /documents     │  │
                      │  ┌────────────┐  │ GET  /documents     │  │
                      │  │ Employee   │  └────────────────────┘  │
                      │  │ Router     │                          │
                      │  │ POST       │  ┌────────────────────┐  │
                      │  │  /search   │  │ Services            │  │
                      │  └────────────┘  │ - Auth (JWT+bcrypt) │  │
                      │                  │ - Search (embeddings)│  │
                      │                  └────────────────────┘  │
                      │                                          │
                      │  ┌──────────┐  ┌──────────────────────┐  │
                      │  │ SQLite   │  │ sentence-transformers │  │
                      │  │ Database │  │ (all-MiniLM-L6-v2)   │  │
                      │  └──────────┘  └──────────────────────┘  │
                      └──────────────────────────────────────────┘
```

### Key Components

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Web Framework | FastAPI | REST API with automatic OpenAPI docs |
| Authentication | python-jose + passlib | JWT tokens with bcrypt password hashing |
| Database | SQLAlchemy + SQLite | User accounts and document metadata |
| Embeddings | sentence-transformers | Semantic vector representations of documents |
| Search | NumPy cosine similarity | Ranked document retrieval by meaning |

---

## Role-Based Access Control (RBAC)

The platform defines two roles:

### Admin
- **Create users** — `POST /api/admin/users`
- **List users** — `GET /api/admin/users`
- **Deactivate users** — `DELETE /api/admin/users/{id}`
- **Upload documents** — `POST /api/admin/documents`
- **List documents** — `GET /api/admin/documents`
- **Delete documents** — `DELETE /api/admin/documents/{id}`

### Employee
- **Search documents** — `POST /api/employee/search`

### How It Works

1. A user logs in via `POST /api/auth/login` and receives a JWT token.
2. The token encodes the user's `username` and `role`.
3. Each router uses a dependency (`require_role`) that inspects the token and rejects requests from users without the required role.
4. Employees who attempt admin endpoints receive a `403 Forbidden` response.

---

## Semantic Search

### How It Works

1. **Indexing** — When an admin uploads a document, the platform:
   - Reads the file content as plain text
   - Generates a 384-dimensional embedding using the `all-MiniLM-L6-v2` model
   - Stores the embedding alongside the document in SQLite

2. **Querying** — When an employee searches:
   - The query text is embedded with the same model
   - Cosine similarity is computed against every indexed document
   - Results are ranked by similarity score and the top-k are returned

3. **Escalation** — If the highest similarity score falls below a configurable threshold (default `0.4`), the response is flagged as `escalated: true` with a message directing the employee to contact HR directly. This prevents low-confidence answers from being treated as authoritative.

### Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `EMBEDDING_MODEL` | `all-MiniLM-L6-v2` | Sentence-transformer model name |
| `ESCALATION_THRESHOLD` | `0.4` | Minimum cosine similarity before escalation |

---

## CI/CD Pipeline

The GitHub Actions workflow (`.github/workflows/ci.yml`) runs on every push and PR to `main`:

| Step | Tool | What It Does |
|------|------|--------------|
| Lint | flake8 | Checks code style and catches syntax errors |
| Test | pytest | Runs the full test suite with verbose output |

The workflow does **not** deploy — it validates code quality only.

### Status Badge

Add this badge to your repo by replacing `<OWNER>/<REPO>` in the badge URL at the top of this file with your GitHub username and repository name.

---

## Running Locally

### Prerequisites

- Python 3.11+
- pip

### Setup

```bash
# Clone the repository
git clone https://github.com/Janhvi-Pandya/hr-doc-intel.git
cd hr-doc-intel

# Create a virtual environment
python -m venv .venv
source .venv/bin/activate    # Linux/macOS
.venv\Scripts\activate       # Windows

# Install dependencies
pip install -r requirements.txt

# (Optional) Create a .env file to override defaults
echo "SECRET_KEY=your-secret-key-here" > .env
```

### Start the Server

```bash
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`. Interactive docs are at `http://localhost:8000/docs`.

### Default Credentials

On first startup, a seed admin account is created:

| Field | Value |
|-------|-------|
| Username | `admin` |
| Password | `admin123` |

**Change this immediately in production.**

### Run Tests

```bash
pytest tests/ -v
```

### Run Linter

```bash
flake8 app/ tests/
```

---

## API Quick Reference

| Method | Endpoint | Auth | Role | Description |
|--------|----------|------|------|-------------|
| POST | `/api/auth/login` | None | Any | Get a JWT token |
| POST | `/api/admin/users` | JWT | Admin | Create a user |
| GET | `/api/admin/users` | JWT | Admin | List all users |
| DELETE | `/api/admin/users/{id}` | JWT | Admin | Deactivate a user |
| POST | `/api/admin/documents` | JWT | Admin | Upload a document |
| GET | `/api/admin/documents` | JWT | Admin | List all documents |
| DELETE | `/api/admin/documents/{id}` | JWT | Admin | Delete a document |
| POST | `/api/employee/search` | JWT | Any | Semantic search |
| GET | `/health` | None | Any | Health check |
