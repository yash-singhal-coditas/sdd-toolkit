---
id: api
title: API Contract
status: DRAFT
version: 0.1.0
owner_role: architect
depends_on: [design, stories]
approved_by: null
approved_at: null
---
<!-- Guidance: OpenAPI-style. Every endpoint lists the AC it serves and its auth. Never invent; ASK about consumers, versioning policy, rate limits. -->
# API Contract

## Conventions
- Base URL: `{{BASE_URL}}/v1` · Format: JSON · Time: ISO 8601 UTC · IDs: {{uuid/int}}
- Authentication: {{Bearer JWT / API key / session cookie}} (details in 03-design.md)

## Endpoints
### GET /{{resources}}
- Summary: {{SUMMARY}} · Serves: AC-001-01 · Auth: {{public | role: X}} · Rate limit: {{N/min}}
- Query: `limit` (1-100, default 20), `cursor`, `{{filter}}`
```yaml
responses:
  "200": { description: OK, content: { application/json: { schema: { $ref: "#/components/schemas/{{Resource}}List" } } } }
  "401": { $ref: "#/components/responses/Problem" }
  "403": { $ref: "#/components/responses/Problem" }
```
### POST /{{resources}}
- Summary: {{SUMMARY}} · Serves: AC-001-02 · Auth: {{role}} · Idempotency-Key: {{yes/no}}
```yaml
requestBody: { required: true, content: { application/json: { schema: { $ref: "#/components/schemas/{{Resource}}Create" } } } }
responses: { "201": {description: Created}, "400": {$ref: "#/components/responses/Problem"}, "409": {$ref: "#/components/responses/Problem"}, "422": {$ref: "#/components/responses/Problem"} }
```

## Schemas
```yaml
{{Resource}}: { type: object, required: [id], properties: { id: {type: string}, {{field}}: {type: string} } }
```

## Error Model
<!-- Proposed default: RFC 9457 problem+json. ASK user to confirm or choose a custom envelope. -->
```json
{ "type": "https://errors.{{DOMAIN}}/validation", "title": "Validation failed", "status": 422,
  "detail": "{{HUMAN_MESSAGE}}", "instance": "/v1/{{resources}}", "traceId": "{{ID}}",
  "errors": [{ "field": "{{FIELD}}", "code": "{{CODE}}" }] }
```
| Status | Meaning | Retry? |
|---|---|---|
| 400/422 | validation | no |
| 401/403 | authN/authZ | no |
| 404/409 | missing/conflict | no |
| 429 | rate limited (`Retry-After`) | yes |
| 5xx | server error | yes (idempotent only) |

## Pagination
- Style: {{cursor | offset}}; response envelope `{ "items": [], "nextCursor": null }`; max page size 100.

## Versioning & Deprecation
- Scheme: {{URI /v1 | header}}; breaking change = new major; deprecation notice {{N}} months via `Deprecation`/`Sunset` headers.

## Rate Limits
| Scope | Limit | Window | Response |
|---|---|---|---|
| {{per user/IP/key}} | {{N}} | {{1 min}} | 429 + `Retry-After` |

## Authorization Matrix
| Endpoint | Anonymous | {{ROLE_1}} | {{ROLE_2}} |
|---|---|---|---|
| GET /{{resources}} | no | yes | yes |

## Open Questions
- None
## Assumptions
- {{ASSUMPTION}}
