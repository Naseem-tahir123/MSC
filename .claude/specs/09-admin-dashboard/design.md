# 09 Admin Dashboard & Settings: Design

## Data model
### SystemSetting (`apps.common`)
`key` (PK), `value` jsonb, `updated_by`, `updated_at`. Typed access through a registry in
`apps/common/settings_registry.py` (key → type, default, description):
`org_name`, `contact_email`, `email_sender`, `dues_reminder_enabled` (bool, default false),
`whatsapp_group_link`, `payment_accounts` (list of {method, title, account_no}).
Village list editing reuses `members.Village` (active flag, add/rename).
Values are cached in Redis for 60 s and invalidated on write.

## Services
| Function | Module |
|----------|--------|
| `get_setting(key)`, `set_setting(actor, key, value)` | `common.services` (audit) |
| `dashboard_counters(on=None)` | `common.services` or a thin `apps.dashboard` composer calling `members.services`, `finance.services`, `events.services` only (no model imports) |
| `search_audit(filters, cursor)` | `audit.services` |
| `member_home(user)` | composer: `finance.statement`, `events.next_registered`, `comms.latest_opportunities(3)` |

## API (`/api/v1`)
| Method | Path | Permission |
|--------|------|------------|
| GET | `/admin/dashboard` | `dashboard.view` |
| GET | `/audit-log?entity_type=&entity_id=&actor=&from=&to=` | `audit.view` |
| GET, PUT | `/settings`, `/settings/{key}` | `settings.manage` |
| GET | `/settings/public` | Public (org name, contact email) |
| GET, POST, PATCH | `/villages` (manage) | `settings.manage` |
| GET | `/me/home` | User |

## Frontend
| Route | Screen |
|-------|--------|
| `(member)/home` | Dues card (status colour + text), next event, 3 opportunities; skeleton loading |
| `(cabinet)/manage` | Dashboard counters as cards linking to filtered lists |
| `(cabinet)/manage/audit` | Filters + DataTable (collapses to cards < 640 px) with a before/after diff view |
| `(cabinet)/manage/settings` | Settings form, village list editor |
| `src/components/ui/DataTable.tsx` | Sort, filter, paginate; mobile card mode (if not built earlier) |

## E2E (`frontend/e2e/`)
- Playwright projects: Chromium desktop + Android mobile profile (Pixel 5).
- Fixtures: a seed command `manage.py seed_e2e` (Super Admin, President, Secretariat, Finance,
  Portfolio Lead, members, villages, a current term); Mailpit API to read emails; freezegun-like
  date control via a dev-only `POST /api/test/clock` endpoint enabled only when
  `E2E_CLOCK_ENABLED=1` (never in prod settings).
- One spec file per journey (`j1-join.spec.ts` … `j5-opportunity.spec.ts`).
- CI: a job that runs `docker compose up -d`, seeds, then runs Playwright on merge to `main`/`development`.

## Testing strategy
- Counter correctness with seeded fixtures; permission tests; settings cache invalidation;
  audit search filters; E2E J1–J5.
