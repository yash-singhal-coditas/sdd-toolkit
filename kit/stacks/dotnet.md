# Stack pack: .NET (ASP.NET Core)
Pin current LTS .NET SDK at project start (`global.json`); record in ADR.

## Layout
```
src/<App>.Api (controllers/minimal APIs, Program.cs)  src/<App>.Application  src/<App>.Domain  src/<App>.Infrastructure (EF Core, migrations)
tests/<App>.UnitTests  tests/<App>.IntegrationTests  tests/e2e  <App>.sln  Directory.Build.props  Dockerfile  .editorconfig
```
- Options pattern for config (env/user-secrets locally); DI built-in; DTOs separate from entities; FluentValidation or DataAnnotations.

## Tooling
- Tests: xUnit (or NUnit) + FluentAssertions/NSubstitute; integration: `WebApplicationFactory` + Testcontainers; contract: OpenAPI validator. E2E: Playwright (.NET or JS).
- Lint/format: `dotnet format` + analyzers (warnings as errors). Typecheck = `dotnet build`.
- Audit: `dotnet list package --vulnerable`; SAST: CodeQL/Semgrep/Security Code Scan.

## state.json build.*
- test_command: `dotnet test --no-build` (after build) or `dotnet test` · lint_command: `dotnet format --verify-no-changes` · typecheck_command: `dotnet build -warnaserror` · e2e_command: `npx playwright test`

## Dockerfile pattern
Multi-stage: sdk image restore (copy csproj first) + publish -> aspnet runtime image, non-root user, `ASPNETCORE_URLS`, health checks endpoint `/health`.

## CI notes
Cache NuGet packages; `dotnet restore --locked-mode`; apply EF migrations (bundle or script) in integration job; publish TRX/coverage.

## Pitfalls
- EF Core tracking/N+1/lazy loading; missing `AsNoTracking` for reads; migrations not reviewed.
- `async void`, `.Result`/`.Wait()` deadlocks; missing `CancellationToken`.
- `DateTime` vs `DateTimeOffset` (use UTC); decimal for money.
- Developer exception page or Swagger exposed in production; permissive CORS; secrets in appsettings.
- HttpClient misuse (use IHttpClientFactory).
