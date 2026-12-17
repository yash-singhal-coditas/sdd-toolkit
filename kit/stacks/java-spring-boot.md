# Stack pack: Java + Spring Boot
Pin current LTS JDK and Spring Boot release at project start; record in ADR. Build tool per ADR (Gradle or Maven).

## Layout
```
src/main/java/<pkg>/{web (controllers), service, repository, domain, config, security}
src/main/resources/{application.yml, db/migration (Flyway/Liquibase)}
src/test/java (unit + @SpringBootTest/slice)  src/integrationTest (optional)  build.gradle|pom.xml  Dockerfile
```
- Constructor injection; DTOs separate from entities; validation via Bean Validation; profiles per environment (secrets via env).

## Tooling
- Tests: JUnit 5 + Mockito/AssertJ; integration: Testcontainers; contract: Spring Cloud Contract or OpenAPI validator. E2E: Playwright.
- Lint/format: Spotless/Checkstyle; static analysis SpotBugs/PMD; typecheck = compile.
- Audit: OWASP dependency-check; SAST: CodeQL/Semgrep.

## state.json build.*
- Gradle: test `./gradlew test` · lint `./gradlew spotlessCheck checkstyleMain` · typecheck `./gradlew compileJava compileTestJava` · e2e `npx playwright test`
- Maven: test `./mvnw test` · lint `./mvnw spotless:check` · typecheck `./mvnw -q compile test-compile`

## Dockerfile pattern
Multi-stage: build (wrapper, layered jar) -> JRE-slim runtime, non-root, container-aware JVM flags, Actuator `/actuator/health` healthcheck; or buildpacks image.

## CI notes
Cache Gradle/Maven; Testcontainers needs Docker in runner; publish test reports; run Flyway migrate in integration job.

## Pitfalls
- Entities exposed directly in APIs; lazy-loading/N+1; open-session-in-view.
- `@Transactional` on private/self-invoked methods does nothing.
- Actuator endpoints exposed unauthenticated; permissive CORS; default security config left on.
- Heavy startup in tests (`@SpringBootTest` everywhere) — prefer slices.
- Time zones (use `Instant`/UTC); `BigDecimal` for money.
