# MSC frontend

Next.js (App Router) + TypeScript + Tailwind CSS.

```
src/app/(public)/    public site (SSR)
src/app/(member)/    member portal
src/app/(cabinet)/   cabinet "Manage" area
src/components/ui/   owned UI components
src/lib/api/         REST client for /api/v1 (session + CSRF)
```

```bash
npm install
npm run dev        # http://localhost:3000
npm run lint
npm run typecheck
npm run build
```
