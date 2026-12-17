---
id: ux-system
title: UX System
status: DRAFT
version: 0.1.0
owner_role: ux
depends_on: [vision, nfr]
approved_by: null
approved_at: null
---
<!-- Guidance: cross-module UX rules; module ux.md files reuse these. ASK about brand/design system, devices, languages. -->
# UX System

## Design System & Principles
- Design system / brand: {{NAME or none}} · Component library: {{LIB}} · Tone: {{TONE}}

## Navigation & Information Architecture
```mermaid
flowchart TD
  Home --> {{MODULE_A}}
  Home --> {{MODULE_B}}
```

## Shared Patterns & States
| Pattern | Empty | Loading | Error | Success |
|---|---|---|---|---|
| list/table | {{PATTERN}} | skeleton | inline + retry | — |
| form | — | disabled submit + spinner | field + summary errors | toast/confirmation |
| page | {{PATTERN}} | skeleton | error page + trace id | — |

## Accessibility (WCAG 2.2 AA)
- Keyboard operable, visible focus, contrast 4.5:1 / 3:1 UI, target size >= 24px, announced status messages, reduced motion.
- Verified by axe in e2e + manual keyboard/screen-reader pass.

## Internationalization
- Locales: {{LIST}} · Direction: {{LTR/RTL}} · Formats: {{date/number/currency}} · Strings externalised.

## Responsive Breakpoints
| Name | Min width | Notes |
|---|---|---|
| mobile | 0 | {{NOTE}} |
| tablet | {{768}} | {{NOTE}} |
| desktop | {{1280}} | {{NOTE}} |

## Content & Microcopy Guidelines
- {{GUIDELINE}}

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
