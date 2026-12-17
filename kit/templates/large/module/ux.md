---
id: {{MOD_SLUG}}/ux
title: {{MODULE_NAME}} — UX
status: DRAFT
version: 0.1.0
owner_role: ux
depends_on: [{{MOD_SLUG}}/stories, ux-system]
approved_by: null
approved_at: null
---
<!-- Guidance: reuse patterns from 00-project/ux-system.md; document only module specifics. Every screen lists all four states. -->
# {{MODULE_NAME}} — UX

## User Flows
```mermaid
flowchart TD
  A[{{ENTRY}}] --> B[{{SCREEN}}] --> C[{{OUTCOME}}]
  B -- error --> D[{{ERROR_PATH}}]
```
- Flow {{NAME}} serves US-{{MOD}}-001.

## Screens & States
| Screen | Route | Purpose | Empty | Loading | Error | Success | Serves |
|---|---|---|---|---|---|---|---|
| {{SCREEN}} | /{{path}} | {{PURPOSE}} | {{msg+CTA}} | {{skeleton}} | {{msg+retry}} | {{feedback}} | US-{{MOD}}-001 |

### Wireframe: {{SCREEN}}
```text
+------------------+
| {{CONTENT}}      |
+------------------+
```

## Forms & Validation
| Field | Rules | Error message |
|---|---|---|
| {{FIELD}} | {{RULES}} | {{MESSAGE}} |

## Accessibility, i18n & Responsive Notes
- Module-specific deviations from ux-system: {{NONE or list}} (WCAG 2.2 AA applies)

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
