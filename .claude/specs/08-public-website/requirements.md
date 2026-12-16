# 08 Public Website: Requirements

## Purpose
The public can learn what MSC is, who leads it and how to join (BR-08). Pages are fast on slow
mobile networks and readable without JavaScript.

## SRS references
FR-PUB-01–05, §11.1 SITE_PAGE / CONTACT_MESSAGE, §12.2 Site rows, §13.1 public IA, §13.2
design system, NFR-02 (performance), NFR-10 (WCAG), §14.2 (public visibility of names/photos).

## User stories
- As a parent in the valley, I want to read what MSC does and who leads it.
- As a student, I want to find the Join page and upcoming public events.
- As the Secretariat, I want to edit the Home and About text without a developer.

## Functional requirements
| ID | Priority | Requirement |
|----|----------|-------------|
| FR-PUB-01 | Must | The system shall serve public pages: Home, About (history, mission, aims), Leadership (current term's appointments), Events (upcoming and past, public only), Announcements (public only), Join, Contact. |
| FR-PUB-02 | Must | The Leadership page shall be generated from active appointments; no manual editing of names. |
| FR-PUB-03 | Must | Users with `site.content.edit` shall edit About/Home text and images through the admin interface, without a deploy. |
| FR-PUB-04 | Must | The Contact form shall store messages and email them to a configured address. It shall have rate limiting and a honeypot field; no CAPTCHA requiring third-party scripts in MVP. |
| FR-PUB-05 | Must | Public pages shall render without login and without client-side JavaScript being required for content (server-rendered). |
| NFR-02 | Must | Home page LCP ≤ 2.5 s on simulated Slow 4G; page weight ≤ 500 KB excluding the hero image (hero ≤ 150 KB, WebP). |

## Acceptance criteria
- **AC-1** All public routes return complete HTML content with JavaScript disabled.
- **AC-2** The Leadership page lists current appointments by position order with name and photo
  (leadership holders' names are public per §14.2); it changes on the term start date with no
  edit.
- **AC-3** Editing the About page through the cabinet UI shows on the public page within one
  minute (ISR revalidation or no-cache).
- **AC-4** The contact form is rate-limited at 3/hour per IP (429). Submissions with the honeypot
  filled are silently discarded (200, not stored). Valid messages are stored and emailed to the
  `contact_email` setting.
- **AC-5** Lighthouse CI on the home page: performance ≥ 90 on mobile, accessibility ≥ 95; axe
  shows no serious/critical violations.
- **AC-6** Members-only events and non-public announcements never appear on public pages.

## Permissions
| Action | Permission |
|--------|-----------|
| View pages | Public |
| Edit site pages | `site.content.edit` |
| Read contact messages | `site.content.edit` ⚠ (Secretariat) |

## Out of scope
- Blog/news beyond announcements; Urdu UI (Phase 4); photo consent workflows beyond a
  per-image "consent recorded" checkbox.

## Open questions
- ⚠ About-page content (history, mission, aims) to be supplied by the cabinet.
- ⚠ Photo consent default: never publish photos of women members without explicit consent (§14.2).
