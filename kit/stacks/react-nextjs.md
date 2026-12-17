# Stack pack: React / Next.js
Pin current Node LTS, React and Next.js (if used) at project start; record in ADR.

## Layout
```
src/app/ (routes, layouts)  src/components/  src/features/<module>/  src/lib/ (api client, utils)  src/i18n/
public/  tests/{unit,e2e}/  next.config  tsconfig.json  eslint config  Dockerfile  .env.example
```
- Server components by default (Next); client components only for interactivity. Feature-folder per module.
- Data fetching via a typed client generated from 04-api.md (OpenAPI) where possible.

## Tooling
- Unit/component: Vitest or Jest + React Testing Library. E2E: Playwright + axe (@axe-core/playwright). Visual states: Storybook optional.
- Lint/format: ESLint (incl. jsx-a11y, react-hooks) + Prettier. Typecheck: `tsc --noEmit`.
- Perf: Lighthouse CI / Web Vitals; bundle analyzer.

## state.json build.*
- test_command: `npm test` · lint_command: `npm run lint` · typecheck_command: `npx tsc --noEmit` · e2e_command: `npx playwright test`

## Dockerfile pattern
Multi-stage: deps -> build (`next build`, standalone output) -> runtime (slim, non-root, `NODE_ENV=production`). Static-only SPA: build then serve via nginx/CDN.

## CI notes
Cache package store and `.next/cache`; run Playwright with browsers installed (`npx playwright install --with-deps`) against preview/staging URL; upload traces on failure.

## Pitfalls
- Hydration mismatches (dates, random, locale) — render deterministic markup.
- Secrets in `NEXT_PUBLIC_*` are public; never put secrets there.
- Missing empty/loading/error states (use error boundaries, Suspense fallbacks).
- Accessibility: use semantic elements, label inputs, manage focus on route change/modals.
- Over-fetching on client; avoid waterfalls; image optimisation; i18n keys instead of literals.
- Flaky e2e: use role/label selectors, no fixed sleeps; tag tests with AC IDs.
