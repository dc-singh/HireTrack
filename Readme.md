[![tests](https://github.com/dc-singh/HireTrack/actions/workflows/tests.yml/badge.svg)](https://github.com/dc-singh/HireTrack/actions/workflows/tests.yml)


# HireTrack

A multi-tenant job-application tracker API built with FastAPI, PostgreSQL and SQLAlchemy 2.0.

Job seekers track applications across portals, referrals and email. Spreadsheets answer "where did
I apply?" — they do not answer "what responded?", "which are going stale?" or "what changed on this
one?". HireTrack keeps that record behind an authenticated REST API, with per-user isolation enforced
in every query.

---

## Stack

| Layer | Choice |
|---|---|
| Web framework | FastAPI |
| ORM | SQLAlchemy 2.0 (typed `Mapped` models) |
| Database | PostgreSQL |
| Migrations | Alembic |
| Validation | Pydantic v2 + pydantic-settings |
| Auth | OAuth2 password flow, JWT (HS256), bcrypt |
| Tests | pytest + FastAPI TestClient |

---

## Quickstart

```bash
git clone https://github.com/dc-singh/HireTrack.git
cd HireTrack

python -m venv venv
source venv/bin/activate            # Windows: venv\Scripts\Activate.ps1
pip install -r requirements.txt

cp .env.example .env                # Windows: copy .env.example .env
# edit .env: DATABASE_URL and SECRET_KEY are required — the app refuses to start without them

createdb -U postgres Backend_db      # or: psql -U postgres -c "CREATE DATABASE Backend_db;"
alembic upgrade head                 # builds the schema from the migrations

uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs and use **Authorize** after calling `/api/v1/auth/login`.

Generate a signing key with:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

---

## API

All application routes require a bearer token and are scoped to the token's owner.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/health` | Liveness — does not touch the database |
| `GET` | `/ready` | Readiness — executes `SELECT 1`, returns `503` if PostgreSQL is down |
| `POST` | `/api/v1/auth/register` | Create an account (`201`) |
| `POST` | `/api/v1/auth/login` | Exchange credentials for a JWT (form-encoded) |
| `GET` | `/api/v1/auth/me` | The authenticated profile |
| `POST` | `/api/v1/applications` | Record an application (`201`) |
| `GET` | `/api/v1/applications` | List the caller's applications |
| `GET` | `/api/v1/applications/{id}` | Read one |
| `PATCH` | `/api/v1/applications/{id}` | Update any editable field |
| `DELETE` | `/api/v1/applications/{id}` | Delete (`204`) |
| `GET` | `/api/v1/applications/{id}/timeline` | Status-change history for one application |
| `GET` | `/api/v1/applications/stats` | Totals, per-status breakdown, response rate, stale count, funnel |

Example:

```bash
TOKEN=$(curl -s -X POST http://127.0.0.1:8000/api/v1/auth/login \
  -d "username=you@example.com&password=your-password" | python -c "import sys,json;print(json.load(sys.stdin)['access_token'])")

curl -s http://127.0.0.1:8000/api/v1/applications/stats -H "Authorization: Bearer $TOKEN"
```

---

## Design decisions

**Foreign records return `404`, never `403`.** Existence is itself information. A `403` tells an
attacker the record is real; a `404` makes another user's row indistinguishable from one that never
existed. The ownership predicate is inside the query — `WHERE id = :id AND user_id = :me` — so a
foreign row is never loaded, rather than loaded and then rejected.

**Aggregates carry the same predicate as row reads.** `/applications/stats` groups by status but is
still constrained to the caller. An aggregate that leaked another tenant's volume would be a
disclosure even though no record is returned.

**Status is a closed vocabulary**: `applied`, `screening`, `interview`, `offer`, `rejected`,
validated at the API edge. Anything else is `422` with the permitted values in the message.

**Status history is written in the same transaction as the change.** `db.flush()` assigns the new
row's id without committing, so the application row and its first history entry commit together —
there is no window in which a status exists that the history does not know about. A `PATCH` that
only touches `notes` writes no history entry.

**Liveness and readiness are separate.** `create_engine` is lazy: the process answers `/health` with
PostgreSQL stopped. `/ready` executes a query and returns `503` when the dependency is unavailable,
which is what a platform's health check needs to distinguish "alive" from "useful".

**Credentials are required, never defaulted.** `database_url` and `secret_key` have no defaults, so
a missing `.env` fails at boot with a validation error instead of silently signing tokens with an
empty key.

---

## Tests

```bash
pytest -q
```

21 tests covering registration and login, per-verb ownership isolation (read, update, delete),
validation edge cases, and the password/JWT primitives. Tests run against PostgreSQL, not SQLite, so
constraints and types behave as they do in production.

Continuous integration runs the suite and `alembic upgrade head` against a fresh PostgreSQL service
on every push (`.github/workflows/tests.yml`).

---

## Schema changes

```bash
alembic revision --autogenerate -m "describe the change"
# read the generated file before applying it
alembic upgrade head
```

Migrations live in `alembic/versions/`. Each environment tracks its position in the chain in the
`alembic_version` table, so `alembic upgrade head` brings any database — a fresh clone, CI, staging —
to the same schema. Model changes and their migration ship in the same commit.

---

## Project layout

```
app/
  main.py                  application factory and router registration
  core/config.py           settings loaded from environment
  core/security.py         bcrypt hashing, JWT encode/decode
  core/deps.py             current-user dependency
  database/db.py           engine, session factory, get_db
  models/                  SQLAlchemy models (User, Application, StatusChange)
  schemas/                 Pydantic request/response models
  routers/                 auth, application, analytics, health
alembic/                   migration environment and versioned migrations
test/                      pytest suite
```

---

## Scope

This repository implements identity, application CRUD, status history and analytics. Job-description
parsing and fit scoring are specified in the project documentation set and are not part of this
implementation.
