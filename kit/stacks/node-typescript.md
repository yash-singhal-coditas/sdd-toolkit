# Stack pack: Node.js + TypeScript
Pin current Node LTS and TypeScript at project start (record in ADR, `.nvmrc`, `engines`).

## Layout
```
src/ {modules|routes}/ services/ repositories/ config/ index.ts   tests/ {unit,integration,e2e}/
package.json tsconfig.json eslint config .prettierrc Dockerfile .env.example
```
- Co-locate unit tests (`*.test.ts`) or mirror in `tests/unit`; integration tests use a real DB (Testcontainers/docker compose).
- Framework per ADR (Fastify/Express/NestJS); validate input with a schema lib (zod/ajv) at the boundary.

## Tooling
- Unit/integration: Vitest or Jest (+ Supertest for HTTP). E2E: Playwright. Contract: OpenAPI validator or Pact.
- Lint/format: ESLint + Prettier. Typecheck: `tsc --noEmit` (strict mode on).
- Audit: `npm audit` / `pnpm audit`; SAST: Semgrep or CodeQL.

## state.json build.*
- test_command: `npm test` · lint_command: `npm run lint` · typecheck_command: `npx tsc --noEmit` · e2e_command: `npx playwright test`
- Ensure package.json defines these scripts; use `npm ci` for installs.

## Dockerfile pattern
Multi-stage: `deps` (npm ci) -> `build` (tsc) -> runtime (slim base, `NODE_ENV=production`, prod deps only, non-root user, HEALTHCHECK). Copy lockfile first for layer caching.

## CI notes
Cache package manager store; steps: install -> lint -> typecheck -> test -> audit -> build image -> e2e on staging.

## Pitfalls
- Unhandled promise rejections; always await and handle errors centrally.
- Config read from `process.env` scattered everywhere — centralise and validate at startup.
- ESM/CJS mismatches; pick one in tsconfig/package.json.
- Date/time zones: store UTC. Floating-point money: use integers/decimal lib.
- Don't log request bodies with PII; set request size limits and timeouts.
