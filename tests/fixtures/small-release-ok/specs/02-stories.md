---
id: stories
title: Stories
status: DRAFT
version: 0.1.0
owner_role: po
depends_on: [requirements]
approved_by: null
approved_at: null
---
# Stories

## Stories
### US-001: Create a todo
As a user I want to create todos.
- Traces: REQ-001, NFR-001
- Priority: Must

#### AC-001-01: Happy path
```gherkin
Given I am logged in
When I submit a title
Then a todo is created
```

#### AC-001-02: Empty title
```gherkin
Given I am logged in
When I submit an empty title
Then I see a validation error
```

## Open Questions
- None
## Assumptions
- [CONFIRMED 2026-01-01] Scope as agreed with the user.
