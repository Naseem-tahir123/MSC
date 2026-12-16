# 08 Public Website: Design

## Data model (`apps.website`)
### SitePage (AuditedModel)
`slug` (PK: `home`, `about`, `join`), `title`, `body_md`, `body_html` (sanitized via
`comms.services.render_markdown`), `hero_key`, `hero_alt`, `photo_consent_recorded` (bool),
`updated_by`.
### SitePageImage
`page`, `image_key`, `alt`, `consent_recorded` (required true to publish), `sort_order`.
### ContactMessage
`id`, `name`, `email`, `message` (≤ 2,000 chars), `ip`, `created_at`, `handled_at`, `handled_by`.
Purged after 12 months (job).

## Services (`apps.website.services`)
| Function | Notes |
|----------|-------|
| `get_page(slug)`, `update_page(actor, slug, data)` | Audit |
| `submit_contact(data, ip)` | Honeypot check; store; `comms.notify`-style email to the `contact_email` setting |
| `public_leadership()` | Wraps `org.services.current_leadership()` + `members.services` public fields |
| `purge_old_contact_messages()` | Daily job |

## API (`/api/v1`)
| Method | Path | Permission |
|--------|------|------------|
| GET | `/site/pages/{slug}` | Public |
| PUT | `/site/pages/{slug}` | `site.content.edit` |
| POST | `/site/pages/{slug}/images` | `site.content.edit` |
| POST | `/contact` | Public, throttle 3/h/IP |
| GET | `/contact-messages`, POST `/contact-messages/{id}/handled` | `site.content.edit` |
| GET | `/leadership/current` | Public (from spec 03; this spec adds photo + public fields) |

## Frontend (`src/app/(public)`)
All pages are **Server Components** fetching from `API_INTERNAL_URL` with
`revalidate: 60`. No client JS is needed for content. Interactive bits (the contact form) use a
server action / plain `<form method="post">` that works without JS.

| Route | Content |
|-------|---------|
| `/` | Hero (WebP ≤ 150 KB, `next/image` with sizes), mission summary, next 3 public events, latest public announcements, Join CTA (apricot accent) |
| `/about` | SitePage `about` |
| `/leadership` | Current term grouped by position |
| `/events`, `/events/[slug]` | Public events (upcoming/past) |
| `/announcements`, `/announcements/[slug]` | Public announcements + WhatsApp share |
| `/join` | SitePage `join` intro + link to the registration flow (spec 04) |
| `/contact` | Form with a honeypot field (visually hidden, `aria-hidden`, `tabindex=-1`) |
| `sitemap.ts`, `robots.ts`, metadata/OpenGraph per page | |

Cabinet: `(cabinet)/manage/site-pages` (Markdown editor + image upload with consent checkbox),
`(cabinet)/manage/contact-messages`.

## CI
- Add Lighthouse CI (`@lhci/cli`) against `next start` for `/`, mobile preset, with assertions
  from AC-5.
- Add Playwright + `@axe-core/playwright` smoke on the public pages.

## Testing strategy
- Backend: honeypot, throttle, sanitization, permission tests.
- Frontend: Playwright with `javaScriptEnabled: false` checks that content is present (AC-1).
