export const meta = { name: 'sdd-review-all', description: 'Optional parallel SDD review fan-out: spec conformance, security, performance (and accessibility for UI). args: {diff, specs, ui}', phases: [{ title: 'Review' }, { title: 'Combine' }] }

const diff = (args && args.diff) || 'git diff sdd/build'
const specs = (args && args.specs) || 'specs/INDEX.md'
const common = 'Read-only: do not edit code. Return findings as a table: ID | Severity(blocker|major|minor|nit) | AC/REQ | file:line | finding | fix.'
const jobs = [
  ['conformance', 'opus', `You are sdd-reviewer. Review spec conformance, design conformance (ADRs), code quality and docs. ${common}\nSPECS: ${specs}\nDIFF: ${diff}`],
  ['security', 'sonnet', `You are sdd-security-reviewer. OWASP, authN/authZ, secrets, input validation, deps, threat model. ${common}\nDIFF: ${diff}`],
  ['performance', 'sonnet', `You are sdd-perf-reviewer. N+1, complexity, caching, bundle size, NFR numbers. ${common}\nDIFF: ${diff}`],
]
if (args && args.ui) jobs.push(['accessibility', 'sonnet', `You are sdd-e2e-tester auditing accessibility (axe via Playwright, keyboard, contrast, ARIA). Never run playwright install in cloud. ${common}\nSPECS: ${specs}`])

phase('Review')
const out = await parallel(jobs.map(([name, model, prompt]) => () => agent(prompt, { label: name, phase: 'Review', model })))

phase('Combine')
const combined = jobs.map(([name], i) => ({ dimension: name, findings: out[i] }))
log(`Reviewed ${combined.length} dimension(s)`)
return combined
