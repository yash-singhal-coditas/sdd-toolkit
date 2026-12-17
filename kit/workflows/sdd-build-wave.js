export const meta = { name: 'sdd-build-wave', description: 'Optional deterministic fan-out of one SDD build wave: parallel dev agents in worktrees, then verify. args: {wave, tasks:[{id, owner, model}], setup, test}', phases: [{ title: 'Build' }, { title: 'Verify' }] }

const AGENT = { backend: 'sdd-backend-dev', frontend: 'sdd-frontend-dev', data: 'sdd-data-engineer', devops: 'sdd-devops', test: 'sdd-test-engineer' }
const tasks = (args && args.tasks) || []
const wave = (args && args.wave) || 0

phase('Build')
log(`Wave ${wave}: ${tasks.length} task(s), max 6 concurrent`)
const results = []
for (let i = 0; i < tasks.length; i += 6) {
  const batch = tasks.slice(i, i + 6)
  const out = await parallel(batch.map(t => () => agent(
    `You are ${AGENT[t.owner] || 'sdd-backend-dev'}. Implement exactly one task with TDD (tests carry AC ids). Stay inside the task's Files list. Project-local dependencies only (never install globally). Commit on your worktree branch. Read ~/.claude/sdd-kit/CONTRACT.md and the specs; return the CONTRACT section 7 report.\nTASK: ${t.id}\nSETUP CMD: ${(args && args.setup) || 'none'}\nTEST CMD: ${(args && args.test) || 'none'}`,
    { label: t.id, phase: 'Build', model: t.model || 'sonnet', isolation: 'worktree' }
  )))
  out.forEach((r, j) => results.push({ id: batch[j].id, report: r }))
}

phase('Verify')
log('Scope-check, merge into sdd/build, run tests and retry ladder are done by the /sdd-build skill in the main thread.')
return results
