# Task Manager API

REST API for managing projects, tasks and comments.
Built with **FastAPI**, **PostgreSQL**, **SQLAlchemy** and **Alembic**, with **JWT** login and role-based permissions.

## Roles

| Role | What they can do |
|------|------------------|
| `admin` | Everything: read, create, update and delete all data, manage users and roles |
| `secretary` | Read **all** data, but cannot create, update or delete anything |
| `user` | Read and change **only their own** projects, tasks and comments |

Registering through `POST /auth/register` always creates a `user`.

## How to run

1. **Clone and install**
   ```bash
   git clone https://github.com/hilalevy1111-coder/task-manager-api.git
   cd task-manager-api
   python -m venv .venv
   .venv\Scripts\activate        # Windows  (Mac/Linux: source .venv/bin/activate)
   pip install -r requirements.txt
   ```
2. **Create an empty PostgreSQL database** named `task_manager` (for example in pgAdmin).
3. **Create a `.env` file** - copy `.env.example` to `.env` and fill in your values:
   ```env
   DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/task_manager
   JWT_SECRET=some-long-random-string
   ACCESS_TOKEN_EXPIRE_MINUTES=60
   ```
4. **Create the tables with the migrations**
   ```bash
   alembic upgrade head
   ```
5. **Create the first admin**
   ```bash
   python create_admin.py
   ```
6. **Run the server**
   ```bash
   uvicorn main:app --reload
   ```

## How to call the API

Open **http://127.0.0.1:8000/docs** (Swagger).

1. `POST /auth/register` - create a regular user (or use the admin you created).
2. Click **Authorize** (top right), enter username + password, click Authorize.
   Swagger calls `POST /auth/login`, gets a JWT and sends it with every call
   in the header `Authorization: Bearer <token>`.
3. Now call any endpoint.

Without a token you get **401 Unauthorized**. With a token but without permission you get **403 Forbidden**.

## Endpoints

| Method | URL | Who |
|--------|-----|-----|
| POST | `/auth/register` | everyone (creates a `user`) |
| POST | `/auth/login` | everyone - returns a JWT |
| GET | `/auth/me` | any logged-in user |
| GET | `/users` | admin, secretary |
| GET | `/users/{id}` | admin, secretary, or the user themselves |
| POST | `/users` | admin |
| PUT | `/users/{id}/role` | admin |
| DELETE | `/users/{id}` | admin |
| POST | `/projects` | admin, user |
| GET | `/projects` | admin/secretary: all - user: own |
| GET / PUT / DELETE | `/projects/{id}` | read: admin, secretary, owner - change: admin, owner |
| POST | `/tasks` | admin (for anyone), user (for themselves) |
| GET | `/tasks?status_filter=&priority=&project_id=` | admin/secretary: all - user: own |
| GET / PUT / DELETE | `/tasks/{id}` | read: admin, secretary, owner - change: admin, owner |
| POST | `/tasks/{id}/comments` | admin, task owner |
| GET | `/tasks/{id}/comments` | admin, secretary, task owner |
| DELETE | `/comments/{id}` | admin, comment author |

## Project structure

```text
task-manager-api/
├── alembic/            migrations (alembic/versions = the migration files)
├── routers/            endpoints, one file per resource
│   ├── auth.py  users.py  projects.py  tasks.py  comments.py
├── database.py         DB connection + get_db
├── models.py           SQLAlchemy tables
├── schemas.py          Pydantic: what comes in / goes out
├── enums.py            Role, TaskStatus, TaskPriority
├── security.py         password hashing + JWT
├── dependencies.py     get_current_user, require_roles
├── permissions.py      who can read / write what
├── create_admin.py     creates the first admin
└── main.py             creates the app and connects the routers
```
See all screenshots in [SCREENSHOTS.md](SCREENSHOTS.md)