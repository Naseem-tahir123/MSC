# ADR 0001: Modular monolith

- Status: Accepted
- Date: 2026-12-16

## Context
MSC needs one system of record for membership, leadership terms, dues, events and announcements. It will have about 2,000 users and be maintained by one volunteer developer at a time, on a budget of about Rs 3,000/month.

## Decision
One Django + DRF backend and one PostgreSQL database, with a Next.js front end and a Celery worker. Everything is deployed with Docker Compose on a single VPS.

The code is split into domain apps under `backend/apps/`. Each app owns its tables and exposes a `services.py`. Other apps read its data only through those services. The one exception is foreign keys to `accounts.User`. Side effects that cross apps are explicit service calls inside one DB transaction.

## Consequences
- One deploy, one database, one log stream.
- Module boundaries keep finance, membership and RBAC from tangling, so a module can be split out later if that is ever needed.
- No service discovery or distributed transactions.
