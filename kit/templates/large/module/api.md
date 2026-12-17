---
id: {{MOD_SLUG}}/api
title: {{MODULE_NAME}} — API Contract
status: DRAFT
version: 0.1.0
owner_role: architect
depends_on: [{{MOD_SLUG}}/design, {{MOD_SLUG}}/stories]
approved_by: null
approved_at: null
---
<!-- Guidance: OpenAPI-style; conventions (error model, pagination, versioning) inherited from 00-project/architecture.md unless overridden here. Each endpoint lists AC served + auth. -->
# {{MODULE_NAME}} — API Contract

## Conventions
- Base path: `/v1/{{module-slug}}` · Error model: RFC 9457 problem+json (confirm with user) · Pagination: cursor, max 100

## Endpoints
### GET /{{resources}}
- Summary: {{SUMMARY}} · Serves: AC-{{MOD}}-001-01 · Auth: {{public | role}} · Rate limit: {{N/min}}
```yaml
responses: { "200": {description: OK}, "401": {$ref: "#/components/responses/Problem"}, "403": {$ref: "#/components/responses/Problem"} }
```
### POST /{{resources}}
- Summary: {{SUMMARY}} · Serves: AC-{{MOD}}-001-02 · Auth: {{role}}
```yaml
requestBody: { required: true, content: { application/json: { schema: { $ref: "#/components/schemas/{{Resource}}Create" } } } }
responses: { "201": {description: Created}, "422": {$ref: "#/components/responses/Problem"} }
```

## Schemas
```yaml
{{Resource}}: { type: object, required: [id], properties: { id: {type: string} } }
```

## Error Model
- Module-specific error codes:

| code | status | meaning |
|---|---|---|
| {{CODE}} | 409 | {{MEANING}} |

## Events Published / Consumed
| Event | Direction | Payload schema | Consumers |
|---|---|---|---|
| {{event.name}} | publish | {{SCHEMA}} | {{MODULES}} |

## Versioning & Rate Limits
- {{overrides of project defaults, or "inherits project defaults"}}

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
