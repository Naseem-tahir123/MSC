# MSC Digital Platform

System of record for **Mashabrum Student Community**: membership, leadership terms, the dues ledger, events and announcements.

See [`docs/`](docs/) for the Software Requirements Specification, runbook and architecture decisions.

## Stack

| Layer | Choice |
|-------|--------|
| Backend | Python 3.12, Django 5 + DRF (modular monolith), Celery + Redis |
| Database | PostgreSQL 16 |
| Front end | Next.js (App Router) + TypeScript + Tailwind CSS |
| Proxy | Caddy |
| Dev services | Mailpit (email), SeaweedFS (S3-compatible storage) |

## Layout

```
backend/    Django project (config/) and domain apps (apps/)
frontend/   Next.js app
infra/      Caddy config and deploy scripts
docs/       SRS, runbook, ADRs
```

## Quick start

```bash
cp .env.example .env
docker compose up --build
```

- App: http://localhost:8080
- API health: http://localhost:8080/api/health
- Django admin: http://localhost:8080/admin
- Mailpit: http://localhost:8025
- S3 endpoint: http://localhost:8333

### Without Docker

```bash
cd backend && uv sync && uv run python manage.py runserver
cd frontend && npm install && npm run dev
```
