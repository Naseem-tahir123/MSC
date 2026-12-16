# 07 Announcements & Notifications: Requirements

## Purpose
Announcements and opportunities (admissions, scholarships) reach members by email and
in-platform, and are archived (BR-07). WhatsApp stays the chat channel, and every announcement
links back to the platform through a "Share to WhatsApp" button. This spec also centralizes all
notification and email delivery (batching, retries, preferences) for the other modules.

## SRS references
FR-ANN-01–07, §8.5 publishing, §11.1 ANNOUNCEMENT / NOTIFICATION / NOTIFICATION_PREFERENCE,
§11.4 indexes, §12.2 Comms rows, SEC-07 (sanitized Markdown), NFR-05 (retries), §15.3.

## User stories
- As the Information Secretary, I want to post a scholarship with a deadline, so that members
  get an email and it drops off "open" after the deadline.
- As a member, I want an inbox of notifications and control over which emails I get.
- As a member with arrears, I want a reminder on the 5th of each month (if Finance enables it).

## Functional requirements
| ID | Priority | Requirement |
|----|----------|-------------|
| FR-ANN-01 | Must | Publishers shall create announcements: title, body (limited Markdown), category (General, Opportunity, Event, Finance, Urgent), audience (Public, All members, Cabinet), optional deadline and external link. |
| FR-ANN-02 | Must | Opportunities shall show their deadline and be listable by "closing soon". They are archived automatically after the deadline. |
| FR-ANN-03 | Must | Publishing to members shall send an email to each member who has not opted out of that category, plus an in-platform notification. Urgent cannot be opted out of. |
| FR-ANN-04 | Must | Every published announcement shall offer a "Share to WhatsApp" button producing a prefilled message with the title and link. |
| FR-ANN-05 | Should | Event reminders 24 hours before start to registered members. |
| FR-ANN-06 | Must | Members shall set per-category email preferences. |
| FR-ANN-07 | Should | Monthly dues reminder on the 5th to members with arrears, if enabled by Finance. |
| ANN-08 | Must | Lifecycle: draft → published (emails queued in batches of 50/min) → archived (manually, or automatically after the deadline for opportunities). |
| NFR-05 | Must | Email sending retried up to 5 times with backoff; failed sends are visible in admin. |

## Acceptance criteria
- **AC-1** Publishing to "All members" sends one email per active member who has not opted out
  of that category. Urgent ignores opt-out.
- **AC-2** Sending 1,000 emails completes within 30 minutes without timing out the request
  (queued, 50/min batches).
- **AC-3** Each recipient gets exactly one in-platform notification; marking read works singly
  and in bulk.
- **AC-4** An opportunity past its deadline is archived by the daily job and no longer appears
  in `closing_soon` or open lists.
- **AC-5** Markdown is rendered server-side and sanitized with an allow-list; `<script>` and
  `javascript:` URLs are stripped.
- **AC-6** Public announcements are visible to anonymous users; Cabinet-audience ones only to
  cabinet-role holders.
- **AC-7** The WhatsApp share link is `https://wa.me/?text=<urlencoded title + canonical URL>`.
- **AC-8** The event reminder is sent once per registration (idempotent job).

## Permissions
| Action | Permission |
|--------|-----------|
| Create / publish / archive | `announcements.publish` |
| Read | by audience |
| Own inbox / preferences | User |

## Out of scope
- Push notifications (Phase 3 PWA), SMS, WhatsApp API (Phase 4).

## Open questions
- ⚠ TO CONFIRM: the batch rate of 50/min matches the chosen email provider's limits.
