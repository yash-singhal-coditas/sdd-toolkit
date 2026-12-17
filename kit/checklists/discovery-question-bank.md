# Discovery question bank (BA interview)

Used by `/sdd-discover` in the main thread. Format: `Qn [P] question — options` where options are 2–4 typical answers
(turn them into AskUserQuestion options; recommended first; the tool adds "Other" automatically).
Priority: **P1** must be answered before specs, **P2** before design/plan, **P3** nice to have / ask only if relevant.
Ask max 4 questions per call, P1 first, skip anything already answered or observed in code. Record every answer; unanswered = open Q-###.
Never fill a gap with a guess.

## A. Business goal & KPIs
- A1 [P1] What is the primary reason for this project? — new product | replace legacy system | cost/efficiency | compliance/regulatory
- A2 [P1] What problem does it solve, and for whom? — internal staff pain | customer pain | partner/B2B | market opportunity
- A3 [P1] How will success be measured? — revenue/conversion | time or cost saved | adoption/usage | quality/error rate
- A4 [P1] Is there a baseline for the main KPI today? — yes, measured | rough estimate | none yet | not applicable
- A5 [P2] What target and by when? — numeric target+date | directional only | to be set after pilot | unknown
- A6 [P2] What happens if this is not built? — lose revenue | manual work continues | compliance exposure | little impact
- A7 [P3] Is there a strategic initiative or OKR this belongs to? — yes (name) | no | part of a programme | unsure
- A8 [P2] Is this an MVP/pilot or a full product? — MVP then iterate | full v1 | pilot for one team | proof of concept only
- A9 [P3] What does "done" look like to the sponsor? — launch live | KPI hit | users onboarded | handover to ops

## B. Users & personas
- B1 [P1] Who are the user types/roles? — customers | internal staff | admins | partners/API consumers
- B2 [P1] How many users per role (now / 12–36 months)? — <100 | 100–10k | 10k–1M | >1M
- B3 [P2] Technical skill of main users? — non-technical | mixed | technical | developers
- B4 [P2] Devices used? — desktop browser | mobile browser | native mobile app | tablet/kiosk
- B5 [P2] Where are users located (regions/time zones)? — single country | one region | global | unknown
- B6 [P2] Any users with accessibility needs or legal accessibility obligations? — WCAG 2.2 AA required | best effort | public-sector rules | none known
- B7 [P2] Languages needed at launch? — English only | 2–3 languages | many incl. RTL | decide later
- B8 [P3] Is there existing user research/personas? — yes, share | informal knowledge | none | will do research
- B9 [P2] Who are the anonymous vs authenticated users? — all authenticated | mix | public read-only | all anonymous
- B10 [P3] Are there power users/admin personas needing bulk tools? — yes | some | no | unsure

## C. Scope
- C1 [P1] What must the first release include (top 3–5 capabilities)? — free text list | derived from current process | competitor parity | to be prioritised together
- C2 [P1] What is explicitly out of scope? — reporting/analytics | mobile app | integrations | admin tooling
- C3 [P1] Single product or multiple business areas (modules)? — single area | 2–3 areas | many areas | unsure
- C4 [P2] Which features are Must vs Should vs Could? — workshop now | sponsor decides | user votes | all Must
- C5 [P2] Is there a phased roadmap beyond v1? — yes defined | rough ideas | no | depends on v1 results
- C6 [P2] Any fixed-scope deliverables promised to someone? — contract items | demo date | regulatory item | none
- C7 [P3] Is white-labelling / multi-tenancy needed? — single tenant | multi-tenant | per-customer deployment | unsure
- C8 [P2] Is this greenfield or does it touch an existing codebase? — greenfield | extend existing | rewrite | mix

## D. Functional behaviour
- D1 [P1] Walk through the main user journey end to end. — describe now | share doc/diagram | share existing system | record a demo
- D2 [P1] What are the key business rules/calculations? — documented | in people's heads | in legacy code | to be defined
- D3 [P2] Which workflows need approvals or multi-step states? — none | simple approve/reject | multi-level | configurable
- D4 [P2] What notifications are needed? — email | in-app | SMS/push | none
- D5 [P2] Search, filter, sort, export needs? — basic list | full-text search | CSV/Excel export | reporting/BI
- D6 [P2] File uploads/documents? — none | images | office docs/PDF | large files/video
- D7 [P2] Reports/dashboards? — none | operational lists | KPI dashboard | scheduled reports
- D8 [P2] Bulk import/export of data? — none | one-off migration | recurring CSV | API-based
- D9 [P3] Payments or invoicing? — none | card payments | invoicing/subscriptions | marketplace/payouts
- D10 [P2] Scheduled/background jobs? — none | nightly batch | event-driven | real-time streams
- D11 [P3] Real-time features (chat, live updates)? — none | live refresh | collaboration | chat/notifications
- D12 [P2] Admin/back-office functions? — user management | content management | config/feature flags | none
- D13 [P2] What are the edge/failure cases that worry you most? — wrong data | duplicate submissions | partial failure | abuse/fraud
- D14 [P3] Any AI/ML or recommendation features? — none | LLM assistant | classification/extraction | recommendations
- D15 [P3] Email/SMS/templating needs (content owner)? — transactional only | marketing | multi-language templates | none

## E. Data
- E1 [P1] What are the main business entities? — list now | from legacy schema | from forms/spreadsheets | to model together
- E2 [P1] Does the data include personal data (PII)? — yes | maybe | no | sensitive categories (health, finance)
- E3 [P2] Expected data volume now and in 3 years? — <1 GB | 1–100 GB | 100 GB–10 TB | >10 TB
- E4 [P2] Who owns/is the source of truth for each entity? — this system | existing system | third party | mixed
- E5 [P2] Data quality of existing data? — clean | needs cleansing | unknown | no existing data
- E6 [P2] Data retention period and deletion rules? — legally defined | business-defined | indefinite | unknown
- E7 [P2] Backup/recovery expectations? — daily backup | point-in-time | cross-region DR | none specified
- E8 [P3] Reporting/analytics data store needed? — same DB | read replica | warehouse | none
- E9 [P2] Data residency requirements? — specific country/region | EU only | none | unknown
- E10 [P3] Need for historical/audit versions of records? — none | audit log only | full history | time-travel queries
- E11 [P3] Master/reference data (lists, codes) managed by whom? — admins in UI | seeded by devs | external feed | n/a

## F. Integrations
- F1 [P1] Which external/internal systems must it integrate with? — none | 1–2 systems | many | unknown yet
- F2 [P1] For each: direction and data exchanged? — read only | write only | two-way | events/webhooks
- F3 [P2] Do APIs/docs/sandboxes exist for each? — yes documented | partial | no | need to build
- F4 [P2] Authentication to each system? — API key | OAuth2 | SSO/SAML | mTLS/VPN
- F5 [P2] Sync or async, and acceptable latency? — real-time sync | near-real-time | batch daily | on-demand
- F6 [P2] What if an integration is down? — queue and retry | degrade gracefully | block the user | manual fallback
- F7 [P2] Identity provider / SSO? — none (own accounts) | Google/Microsoft | enterprise SAML/OIDC | social login
- F8 [P3] Will third parties consume our API? — no | internal only | partners | public developers
- F9 [P3] Analytics/tracking tools? — none | GA-type web analytics | product analytics | custom events
- F10 [P3] Email/SMS/payment providers already chosen? — yes (name) | prefer suggestions | company standard | none needed

## G. Non-functional requirements
### G1 Performance
- G1.1 [P1] Acceptable response time for key actions? — <200 ms | <1 s | <3 s | no strict target
- G1.2 [P2] Peak concurrent users / requests per second? — <50 users | hundreds | thousands | unknown (needs estimate)
- G1.3 [P3] Any heavy operations (reports, imports) and tolerated duration? — seconds | minutes | async job | none
### G2 Scalability
- G2.1 [P2] Expected growth over 12–36 months? — flat | 2–3x | 10x | unpredictable spikes
- G2.2 [P3] Traffic pattern? — steady | business hours | seasonal peaks | event-driven bursts
### G3 Availability
- G3.1 [P1] Required uptime/SLA? — best effort | 99% | 99.9% | 99.99%
- G3.2 [P2] Acceptable downtime windows? — none | nights/weekends | planned monthly | anytime
- G3.3 [P2] RPO/RTO after disaster? — 24h/24h | 1h/4h | minutes | not defined
### G4 Security
- G4.1 [P1] Authentication method? — email+password | SSO/OIDC | MFA required | passwordless/magic link
- G4.2 [P1] Roles and permission model? — single role | few fixed roles | RBAC configurable | fine-grained/ABAC
- G4.3 [P2] Encryption requirements? — TLS only | at rest too | field-level | customer-managed keys
- G4.4 [P2] Pen-test / security review required before launch? — yes external | internal review | scans only | none
- G4.5 [P3] IP allow-listing / network restrictions? — none | VPN only | corporate IPs | private network
### G5 Privacy
- G5.1 [P1] Privacy regime? — GDPR | CCPA/other state | HIPAA/sector | none known
- G5.2 [P2] Consent, export and erasure needs? — all three | erasure only | consent only | none
- G5.3 [P3] Data processing agreements / sub-processors list needed? — yes | maybe | no | unknown
### G6 Accessibility
- G6.1 [P1] Target WCAG level? — 2.2 AA | 2.1 AA | A only | none required
- G6.2 [P3] Assistive-tech testing needed? — screen reader manual | automated only | external audit | no
### G7 i18n
- G7.1 [P2] Locales, currencies, time zones? — single | few | many | decide later
- G7.2 [P3] Right-to-left or non-Latin scripts? — no | RTL | CJK | both
### G8 Compatibility
- G8.1 [P2] Browser support matrix? — evergreen latest 2 | incl. Safari iOS | legacy IE-class | internal Chrome only
- G8.2 [P3] Minimum screen sizes/devices? — desktop only | responsive | mobile-first | native apps
### G9 Retention & audit
- G9.1 [P2] Which actions must be audit-logged? — logins | data changes | admin actions | all of these
- G9.2 [P2] Audit log retention and tamper-evidence? — 1 yr | 7 yrs | immutable store | not specified
### G10 Maintainability & observability
- G10.1 [P2] Logging/monitoring tools already in use? — cloud native | Datadog-class | ELK/Grafana | none
- G10.2 [P3] Expected release frequency? — continuous | weekly | monthly | quarterly
- G10.3 [P3] Test coverage / quality gates mandated? — yes % target | AC coverage only | none | company standard

## H. Security & compliance
- H1 [P1] Which compliance standards apply? — SOC2 | ISO 27001 | PCI-DSS | HIPAA/none
- H2 [P1] Is there a company security policy or checklist to follow? — yes (share) | informal | no | need to create
- H3 [P2] Data classification of the most sensitive field? — public | internal | confidential | regulated
- H4 [P2] Secrets management standard? — cloud secret manager | Vault | CI secrets only | none yet
- H5 [P2] Third-party/open-source licence restrictions? — permissive only | no copyleft | none | unknown
- H6 [P2] Who approves security sign-off? — security team | CTO | project lead | none
- H7 [P3] Incident/breach notification obligations? — 72h regulatory | contractual | internal only | unknown
- H8 [P3] Logging of PII allowed? — never | masked only | allowed with retention | unknown
- H9 [P3] Vendor risk assessments needed for new SaaS? — yes | for some | no | unknown

## I. UX & design
- I1 [P1] Is there a brand/design system or UI kit? — yes (share) | brand colours only | none, propose | use a component library
- I2 [P2] Existing designs/wireframes? — Figma complete | sketches | none | copy existing system
- I3 [P2] UI style direction? — minimal/clean | data-dense | consumer friendly | match existing app
- I4 [P2] Key screens you can already name? — list now | from legacy | derive from stories | unsure
- I5 [P3] Dark mode / theming needed? — no | dark mode | per-tenant themes | later
- I6 [P3] Onboarding/help/empty-state content owner? — product | support | engineering drafts | none
- I7 [P3] Offline or poor-connectivity support? — no | read-only offline | full offline sync | unsure
- I8 [P3] Print/PDF outputs? — none | printable pages | generated PDFs | both

## J. Environments & hosting
- J1 [P1] Where will it run? — AWS | Azure | GCP | on-prem/other
- J2 [P1] Existing cloud account/landing zone and constraints? — yes with policies | yes free-form | need to create | unknown
- J3 [P2] Environments needed? — dev+prod | dev+stage+prod | plus UAT/preview | per-PR previews
- J4 [P2] Preferred stack/languages or hard constraints? — specified | team skills only | no preference | company standard
- J5 [P2] Containers/Kubernetes or serverless/PaaS? — PaaS | containers on managed service | Kubernetes | serverless
- J6 [P2] CI/CD platform? — GitHub Actions | GitLab CI | Jenkins/Azure DevOps | none yet
- J7 [P2] Source control and branching rules? — GitHub trunk-based | GitFlow | company policy | none yet
- J8 [P3] Domain, DNS and TLS owner? — client IT | us | cloud default domain | unknown
- J9 [P2] Network constraints (VPN, private endpoints, firewalls)? — none | IP allow-lists | private only | unknown
- J10 [P3] Data centre/region restrictions? — specific region | EU | none | unknown

## K. Budget & timeline
- K1 [P1] Hard deadline? — fixed date | soft target | none | event-driven
- K2 [P1] Budget ceiling for build? — fixed | range | not set | time-and-materials
- K3 [P2] Monthly run-cost budget? — <$100 | <$1k | <$10k | not defined
- K4 [P2] Milestone/demo cadence expected? — weekly | fortnightly | monthly | at the end
- K5 [P2] Trade-off priority if conflicts? — scope | time | cost | quality
- K6 [P3] Paid third-party licences allowed? — yes | open-source only | existing licences only | ask each
- K7 [P3] Contractual penalties/dependencies on dates? — yes | no | partial | unknown

## L. Team & ownership
- L1 [P1] Who is the decision-maker/approver of specs and release? — sponsor | product owner | committee | me
- L2 [P1] Who are the stakeholders to consult? — list now | by area | later | none
- L3 [P2] Who will maintain it after launch? — us | client IT | vendor | not decided
- L4 [P2] Team skills available? — full-stack JS | Python | Java/.NET | mixed/unknown
- L5 [P2] Review turnaround expected from stakeholders? — same day | 2–3 days | weekly | unknown
- L6 [P3] Communication channels? — Slack | Teams | email | meetings
- L7 [P3] Project management tool (Jira etc.) and sync wanted? — Jira+Confluence | GitHub Issues | none | other
- L8 [P3] Domain experts available for questions? — yes dedicated | on request | one person | no

## M. Operations & support
- M1 [P1] Who supports users and operates it in production? — project team | client ops | vendor/MSP | not decided
- M2 [P2] Support hours and on-call? — business hours | extended | 24x7 | none
- M3 [P2] Monitoring and alert channels? — Slack/Teams | PagerDuty-class | email | none yet
- M4 [P2] Incident severity definitions/SLAs? — defined | to define | none | company standard
- M5 [P3] Release/deploy windows and approvals? — anytime | windows only | CAB approval | none
- M6 [P3] Training/documentation for end users and operators? — user guide | admin guide | video | none
- M7 [P3] Cost allocation/tagging requirements? — tags required | single bill | per-team | none
- M8 [P3] Data backups tested and by whom? — ops | project team | provider-managed | not decided

## N. Migration from an existing system (brownfield)
- N1 [P1] What exists today? — legacy app | spreadsheets/manual | third-party SaaS | nothing
- N2 [P1] Replace fully, or run in parallel? — big-bang cutover | phased by module | parallel run | coexist long-term
- N3 [P1] Is source code/documentation available? — both | code only | docs only | neither
- N4 [P2] Data to migrate: volume, format, quality? — small clean | large clean | large messy | none
- N5 [P2] Behaviours that must be preserved exactly? — business rules | URLs/APIs | reports | UI layout
- N6 [P2] Known defects/tech debt to fix or keep? — fix | keep for parity | document only | unknown
- N7 [P2] Acceptable downtime at cutover? — none | hours | weekend | n/a
- N8 [P2] Rollback plan to old system required? — yes | for a period | no | unknown
- N9 [P3] Users' training/transition plan? — yes | light | none | unknown
- N10 [P3] Decommission date for the old system? — fixed | after parallel run | undefined | never
