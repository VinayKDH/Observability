# Local Setup

## Backend

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -e backend pytest httpx alembic
cd backend
../.venv/bin/uvicorn app.main:app --reload --port 8000
```

## Frontend

```bash
cd frontend
npm install
npm run dev
```

## Docker Compose

```bash
docker compose up --build
```

Services:

- frontend: `http://localhost:3000`
- backend: `http://localhost:8000`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`
