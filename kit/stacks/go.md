# Stack pack: Go
Pin current stable Go toolchain at project start (`go.mod` go directive); record in ADR.

## Layout
```
cmd/<app>/main.go  internal/{http (handlers), service, store (repo), domain, config}  pkg/ (only if truly public)
migrations/  tests/ (integration/e2e)  go.mod go.sum  Makefile  Dockerfile  .env.example
```
- Small interfaces defined where consumed; `context.Context` first param; config from env, validated at startup.
- Router per ADR (stdlib `net/http` mux, chi, gin, echo).

## Tooling
- Tests: `go test` (table-driven, `-race`), testify optional; integration: Testcontainers-go; contract: OpenAPI validator. E2E: Playwright.
- Lint/format: `gofmt`/`goimports` + golangci-lint. Typecheck: `go vet ./...` (+ compile).
- Audit: `govulncheck ./...`; SAST: gosec/CodeQL.

## state.json build.*
- test_command: `go test -race ./...` · lint_command: `golangci-lint run` · typecheck_command: `go vet ./...` · e2e_command: `npx playwright test`

## Dockerfile pattern
Multi-stage: `golang` build with module cache layer, `CGO_ENABLED=0` static binary -> distroless/scratch runtime, non-root, HEALTHCHECK via binary flag or orchestrator probe.

## CI notes
Cache module + build cache; run `go mod tidy` diff check; `-race` on Linux runners; migrate with golang-migrate/goose in integration job.

## Pitfalls
- Goroutine leaks and missing context cancellation/timeouts; unbounded channels.
- Ignored errors; shadowed `err`; nil interface vs nil pointer.
- Loop variable capture in goroutines; data races (run `-race`).
- HTTP client/server without timeouts; not closing response bodies.
- `time.Time` zones; float money; SQL string concatenation.
