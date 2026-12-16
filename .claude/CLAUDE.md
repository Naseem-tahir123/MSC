# MSC Digital Platform

System of record for Mashabrum Student Community: membership, leadership terms, the dues
ledger, events and announcements. Source of truth for scope is `docs/SRS.pdf`; the
implementable breakdown lives in `.claude/specs/`.

## How we work: spec-driven development
- Every feature is built from a spec in `.claude/specs/<nn>-<name>/`
  (`requirements.md` → `design.md` → `tasks.md`). Index and status: `.claude/specs/README.md`.
- Implement a spec with the `/spec-dev` skill; write a new spec with `/spec-write`.
- Do not build anything that is not in a spec. If a spec is wrong or ambiguous, stop and ask,
  then fix the spec in its own commit before writing code.

## Git rules
- `main` = released code. `development` = integration branch.
- One branch per spec, cut from `development`: `spec/<nn>-<name>`. Merge back via PR into `development`.
- One concise commit per task: imperative subject ≤ 72 chars, optional short body.
- **Never** add `Co-Authored-By`, "Generated with Claude Code", or any AI attribution to
  commits or PRs.
- Never commit `.env` or secrets. Never skip hooks. Never force-push shared branches.

## Stack
- Backend: Python 3.12, Django 5 + DRF, PostgreSQL 16, Celery + Redis, drf-spectacular. `backend/`
- Frontend: Next.js 16 (App Router) + TypeScript + Tailwind 4. `frontend/`
  (Read `frontend/AGENTS.md`: this Next.js version has breaking changes; check
  `node_modules/next/dist/docs/` before writing Next code.)
- Proxy: Caddy. Dev services: Mailpit (email), S3-compatible storage.

## Backend architecture rules (SRS §10.4)
- Modular monolith. Domain apps in `backend/apps/`: `common`, `accounts`, `members`, `org`,
  `finance`, `events`, `comms`, `website`, `audit`.
- A module reads another module's data **only through that module's `services.py`**, never its
  models. Exception: foreign keys to `accounts.User`.
- Cross-module side effects are explicit service calls inside one DB transaction. No event bus.
- API: `/api/v1`, plural kebab-case resources, non-CRUD actions as `POST /{id}/<action>`.
  Session auth + CSRF. Envelope `{"data": ..., "meta": ...}`; errors are RFC 9457 problem
  details. Status codes: 401/403/404/409 (state conflict)/422 (validation)/429.
- Permissions are checked by **permission code** (e.g. `dues.verify`), never by role name.
  Every view declares its permission (deny by default).
- Money is integer **paisa** (`amount_paisa`). Rs 100 = 10000. Never floats.
- Ledger and audit tables are append-only (no UPDATE/DELETE, enforced at DB-role level).
- Business tables inherit `apps.common.models.AuditedModel` (audit fields + soft delete).
- Status columns: `varchar` + `CHECK (status IN (...))`, not native enums.
- Timestamps UTC in the API; UI shows Asia/Karachi.

## Frontend rules (SRS §13)
- Mobile-first (360 px, slow 4G). Public pages are server-rendered and work without JS.
- Route groups: `src/app/(public)`, `(member)`, `(cabinet)`. Owned components in `src/components/ui`.
- Forms: React Hook Form + Zod for UX; the server is authoritative. Server state: TanStack Query.
- WCAG 2.2 AA, tap targets ≥ 44 px, status never by colour alone. Money shown as `Rs 1,200`.
- Hide (not disable) menu items the user lacks permission for.

## Commands
```bash
docker compose up -d db redis            # Postgres on :5433, Redis on :6380
cd backend
uv run python manage.py runserver        # needs .env (copy from .env.example)
uv run pytest                            # tests (needs db + redis up)
uv run ruff check . && uv run ruff format --check . && uv run mypy .
uv run python manage.py makemigrations --check --dry-run
cd frontend
npm run dev | npm run lint | npm run typecheck | npm run build
docker compose up --build                # full stack at http://localhost:8080
```
Local ports 5432/6379/8000 are taken by other services on the dev machine; compose maps
Postgres → 5433, Redis → 6380, backend → 8001. Dev S3 (SeaweedFS) is on :8333.

## Testing expectations
- Ledger, RBAC and membership logic: ≥ 80% coverage, with tests for every acceptance criterion
  in the spec. Authorization: every role × every permission-bearing endpoint.
- Every endpoint: happy path, 401, 403, 422, 409 where applicable.
