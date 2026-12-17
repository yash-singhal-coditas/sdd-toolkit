# Stack packs

Stack packs are reference notes for a specific technology stack. They are loaded ONLY after the stack ADR is decided
(`.sdd/state.json` -> `stack.decided = true`, `stack.adr` set). Never pick a stack from a pack before that: during discovery/design
the architect presents options and the user decides.

Use a pack to: set the project layout, fill `build.test_command / lint_command / typecheck_command / e2e_command` in state.json,
write the Dockerfile and CI, and avoid common pitfalls. Packs contain no version numbers: pin the current LTS/stable of each tool at project start
and record it in the ADR. If the chosen stack has no pack, the architect writes a short equivalent into the ADR.

| Pack | Use for |
|---|---|
| node-typescript.md | Node.js + TypeScript APIs/services |
| react-nextjs.md | React / Next.js web frontends (full-stack or SPA) |
| python-fastapi.md | Python FastAPI services |
| java-spring-boot.md | Java Spring Boot services |
| go.md | Go services/CLIs |
| dotnet.md | .NET (ASP.NET Core) services |

Commands in packs are defaults; confirm against the repo's actual scripts before writing them into state.json.
