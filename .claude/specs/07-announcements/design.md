# 07 Announcements & Notifications: Design

## Data model (`apps.comms`)
### Announcement (AuditedModel)
| Field | Type | Constraints |
|-------|------|-------------|
| id | uuid | PK |
| slug | slug | unique |
| title | varchar(150) | |
| body_md | text | |
| body_html | text | sanitized render cache |
| category | varchar | CHECK in (general, opportunity, event, finance, urgent) |
| audience | varchar | CHECK in (public, members, cabinet) |
| deadline | date | null; required for opportunity ⚠ |
| external_link | url | null |
| status | varchar | CHECK in (draft, published, archived) |
| published_at | timestamptz | |
Index: `(status, category, deadline)`.

### Notification
`id`, `user`, `kind` (announcement, event, finance, membership, system), `title`, `link`,
`read_at`, `created_at`. Index `(user_id, read_at, created_at)`.

### NotificationPreference
`(user, category)` unique, `email_enabled` bool. Missing row = enabled.

### EmailDelivery
`id`, `to_user`, `to_email`, `template`, `context` jsonb, `status` (queued, sent, failed),
`attempts`, `last_error`, `dedupe_key` (unique, null), `created_at`, `sent_at`.
Visible read-only in Django admin (NFR-05).

## Services (`apps.comms.services`)
| Function | Notes |
|----------|-------|
| `render_markdown(md) -> html` | `markdown-it-py` + `nh3` allow-list (SEC-07) |
| `notify(users, kind, title, link, email_template=None, category=None, force=False, dedupe_key=None)` | **The single entry point for all modules.** Creates notifications and queues emails, respecting preferences unless `force` |
| `create/update/publish/archive_announcement` | Publish → resolve the audience via `members.services` / `org.services` → `notify` |
| `whatsapp_share_url(announcement)` | |
| `list_announcements(viewer, category, closing_soon)` | Audience filtering |
| `inbox(user)`, `mark_read(user, ids|all)` | |
| `get/set_preferences(user)` | |

Other specs that sent email directly (accounts, members, finance, events) switch to
`comms.services.notify` / `send_templated_email` in this spec, which keeps one delivery pipeline.

## Delivery pipeline
- `comms.deliver_email(delivery_id)`: Celery, `autoretry_for` SMTP/network errors,
  `max_retries=5`, exponential backoff; marks failed after the last attempt.
- `comms.drain_queue`: every minute, picks ≤ 50 queued deliveries → `deliver_email`
  (rate-limits batches).
- Templates: Django templates `comms/email/<name>.{txt,html}`, plain and accessible.

## API (`/api/v1`)
| Method | Path | Permission |
|--------|------|------------|
| GET | `/announcements?category=&closing_soon=true`, `/announcements/{slug}` | by audience |
| POST, PATCH | `/announcements`, `/announcements/{id}` | `announcements.publish` |
| POST | `/announcements/{id}/publish`, `/archive` | `announcements.publish` |
| GET | `/me/notifications` (cursor) | User |
| POST | `/me/notifications/read` `{ids?: [], all?: bool}` | User |
| GET, PUT | `/me/notification-preferences` | User |

## Background jobs
| Task | Schedule | Notes |
|------|----------|-------|
| `comms.drain_queue` | every minute | 50/min |
| `comms.archive_expired_opportunities` | daily 00:15 PKT | FR-ANN-02 |
| `comms.event_reminders` | every 15 min | events starting in 24 h ± window; `dedupe_key = reminder:<registration_id>` |
| `comms.dues_reminders` | 5th 10:00 PKT | if the `dues_reminder_enabled` system setting is on (spec 09; default off); `finance.services.members_in_arrears(1)`; `dedupe_key = dues:<user>:<YYYY-MM>` |

## Frontend
| Route | Screen |
|-------|--------|
| `(member)/announcements` | Tabs: all / opportunities (closing soon) / inbox; unread badge in nav |
| `(member)/announcements/[slug]` | Rendered body, deadline, external link, Share to WhatsApp button |
| `(member)/settings/notifications` | Per-category toggles (Urgent shown locked on) |
| `(cabinet)/manage/announcements` | List + editor (Markdown with preview), publish/archive |

## Testing strategy
- AC tests; sanitizer XSS cases; preference matrix (category × opted-out × urgent); delivery
  retry with a mocked SMTP failure; dedupe for reminders; a timing test that publishing 1,000
  recipients returns quickly (only queues).
