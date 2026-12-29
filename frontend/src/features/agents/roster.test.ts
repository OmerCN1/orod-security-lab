import { describe, expect, it } from 'vitest'
import type { RunEvent, RunRecord, RunStatus } from '../../types'
import {
  AGENTS,
  agentWorkMs,
  buildRoster,
  describeCommand,
  formatDuration,
  selectedFindingIds,
} from './roster'

let clock = 0

function event(partial: Partial<RunEvent>): RunEvent {
  clock += 1000
  return {
    schema_version: '1',
    event_id: `e${clock}`,
    sequence: clock / 1000,
    run_id: 'run',
    timestamp: new Date(clock).toISOString(),
    agent: 'system',
    event_type: 'run',
    level: 'info',
    message: '',
    payload: {},
    ...partial,
  }
}

function record(partial: Partial<RunRecord> = {}): RunRecord {
  return {
    id: 'run',
    repository_url: 'demo://vulnerable-python',
    base_branch: null,
    trusted: true,
    model: 'qwen2.5-coder:14b',
    status: 'running' as RunStatus,
    phase: 'developer',
    created_at: new Date(0).toISOString(),
    updated_at: new Date(0).toISOString(),
    error: null,
    repository: null,
    findings: [],
    scanners: [],
    scan_complete: null,
    patch: null,
    validation: null,
    review: null,
    pull_request: null,
    metrics: null,
    ...partial,
  }
}

const stateOf = (roster: ReturnType<typeof buildRoster>, id: string) =>
  roster.find((snapshot) => snapshot.definition.id === id)?.state

describe('buildRoster', () => {
  it('seats every agent, in pipeline order, even before a run exists', () => {
    const roster = buildRoster(null, [], false)
    expect(roster.map((snapshot) => snapshot.definition.id)).toEqual(AGENTS.map((a) => a.id))
    expect(roster.every((snapshot) => snapshot.state === 'idle')).toBe(true)
  })

  it('says nothing about an agent whose turn has not come', () => {
    // Otherwise a not-yet-started validator advertises "Compiling, linting…" from the
    // moment the run begins.
    const roster = buildRoster(
      record({ status: 'running' }),
      [event({ agent: 'architect', event_type: 'agent_started' })],
      true,
    )
    const validator = roster.find((snapshot) => snapshot.definition.id === 'validator')
    expect(validator?.state).toBe('idle')
    expect(validator?.stateLabel).toBe('not started')
    expect(validator?.headline).toBe('')
  })

  it('shows the agent holding the baton as working while the run is live', () => {
    const roster = buildRoster(
      record({ status: 'running' }),
      [
        event({ agent: 'architect', event_type: 'agent_started' }),
        event({ agent: 'architect', event_type: 'agent_completed' }),
        event({ agent: 'security', event_type: 'agent_started' }),
      ],
      true,
    )
    expect(stateOf(roster, 'architect')).toBe('done')
    expect(stateOf(roster, 'security')).toBe('working')
    expect(stateOf(roster, 'developer')).toBe('idle')
  })

  it('does not leave an agent working once the run has stopped running', () => {
    // The regression: a paused run's last developer event is an `agent_started`, because
    // the graph interrupted for review and nothing followed. Deriving state from the last
    // event left the card pulsing "working" forever while nothing was running.
    const roster = buildRoster(
      record({ status: 'awaiting_review' }),
      [
        event({ agent: 'developer', event_type: 'agent_started' }),
        event({ agent: 'developer', event_type: 'agent_completed' }),
        event({ agent: 'developer', event_type: 'agent_started' }),
      ],
      false,
    )
    expect(stateOf(roster, 'developer')).not.toBe('working')
    // It started twice, completed once and produced no patch: it failed, it is not busy.
    expect(stateOf(roster, 'developer')).toBe('failed')
  })

  it('marks the reviewer as waiting, not working, while a run is paused for a decision', () => {
    const roster = buildRoster(
      record({
        status: 'awaiting_review',
        review: {
          changed_files: ['app.py'],
          explanation: 'x',
          validation_passed: false,
          validation_summary: 'One or more validation checks failed.',
          can_approve: false,
          revision_count: 0,
          requested_at: new Date(0).toISOString(),
        },
      }),
      [event({ agent: 'reviewer', event_type: 'agent_started' })],
      false,
    )
    const reviewer = roster.find((snapshot) => snapshot.definition.id === 'reviewer')
    expect(reviewer?.state).toBe('waiting')
    expect(reviewer?.stateLabel).toBe('your turn')
    expect(reviewer?.steps.find((step) => step.label === 'Approve')?.ok).toBe(false)
  })

  it('fails the validator when validation did not pass', () => {
    const roster = buildRoster(
      record({
        status: 'awaiting_review',
        validation: {
          passed: false,
          summary: 'One or more validation checks failed.',
          new_high_findings: 0,
          tolerated_failures: 0,
          tests_ran: null,
          commands: [
            { argv: ['/venv/bin/python', '-m', 'compileall', '-q', '.'], return_code: 0, duration_ms: 26 },
            { argv: ['/venv/bin/python', '-m', 'pytest', '-q'], return_code: 1, duration_ms: 482 },
          ],
        },
      }),
      [
        event({ agent: 'validator', event_type: 'agent_started' }),
        event({ agent: 'validator', event_type: 'agent_completed', level: 'warning' }),
      ],
      false,
    )
    const validator = roster.find((snapshot) => snapshot.definition.id === 'validator')
    expect(validator?.state).toBe('failed')
    expect(validator?.stateLabel).toBe('blocked')
    expect(validator?.steps.map((step) => step.ok)).toEqual([true, false])
    expect(validator?.verdict?.tone).toBe('bad')
  })

  it('says a repository without Python was not analysed', () => {
    const roster = buildRoster(
      record({ status: 'failed' }),
      [
        event({ agent: 'architect', event_type: 'agent_started' }),
        event({
          agent: 'architect',
          event_type: 'agent_completed',
          level: 'error',
          message: 'No Python source files found; OROD analyses Python repositories only.',
        }),
      ],
      false,
    )
    const architect = roster.find((snapshot) => snapshot.definition.id === 'architect')
    expect(architect?.state).toBe('failed')
    expect(architect?.stateLabel).toBe('unsupported')
    expect(architect?.headline).toContain('No Python source files found')
    expect(architect?.verdict?.tone).toBe('bad')
  })

  it('flags a repository whose Python is only a small part', () => {
    const roster = buildRoster(
      record({ status: 'completed' }),
      [
        event({ agent: 'architect', event_type: 'agent_started' }),
        event({
          agent: 'architect',
          level: 'warning',
          message: 'Mostly JavaScript code: JavaScript (3), Python (1).',
          payload: { partial: true },
        }),
        event({ agent: 'architect', event_type: 'agent_completed' }),
      ],
      false,
    )
    const architect = roster.find((snapshot) => snapshot.definition.id === 'architect')
    expect(architect?.state).toBe('attention')
    expect(architect?.stateLabel).toBe('partly mapped')
    expect(architect?.verdict?.title).toBe('Only the Python part is analysed')
  })

  it('does not call a scan clean when a scanner failed', () => {
    const roster = buildRoster(
      record({ status: 'completed', scan_complete: false }),
      [
        event({ agent: 'security', event_type: 'agent_started' }),
        event({ agent: 'security', payload: { scanner: 'builtin-python', count: 0, ok: true } }),
        event({
          agent: 'security',
          level: 'warning',
          payload: { scanner: 'bandit', count: 0, ok: false, error: 'ScannerOutputError' },
        }),
        event({ agent: 'security', event_type: 'agent_completed', level: 'warning' }),
      ],
      false,
    )
    const security = roster.find((snapshot) => snapshot.definition.id === 'security')
    expect(security?.state).toBe('attention')
    expect(security?.stateLabel).toBe('incomplete')
    expect(security?.headline).toContain('bandit failed')
    expect(security?.headline).toContain('not the same as clean')
    expect(security?.steps.map((step) => [step.label, step.ok])).toEqual([
      ['builtin-python', true],
      ['bandit', false],
    ])
    expect(security?.verdict?.tone).toBe('bad')
  })

  it('reports a scan in which every scanner failed as failed', () => {
    const roster = buildRoster(
      record({ status: 'failed', scan_complete: false }),
      [
        event({ agent: 'security', event_type: 'agent_started' }),
        event({ agent: 'security', level: 'warning', payload: { scanner: 'bandit', ok: false } }),
        event({ agent: 'security', event_type: 'agent_completed', level: 'error' }),
      ],
      false,
    )
    const security = roster.find((snapshot) => snapshot.definition.id === 'security')
    expect(security?.state).toBe('failed')
    expect(security?.stateLabel).toBe('scan failed')
    expect(security?.verdict?.title).toBe('No scanner completed')
  })

  it('ignores the run record for an agent that has not finished in the visible stream', () => {
    // Replay hands back a prefix of the events while the run record stays final. An agent
    // still in flight must report what is known so far, not the eventual answer.
    const roster = buildRoster(
      record({
        status: 'awaiting_review',
        validation: {
          passed: false,
          summary: 'failed',
          new_high_findings: 0,
          tolerated_failures: 0,
          tests_ran: null,
          commands: [],
        },
      }),
      [event({ agent: 'validator', event_type: 'agent_started' })],
      true,
    )
    const validator = roster.find((snapshot) => snapshot.definition.id === 'validator')
    expect(validator?.state).toBe('working')
    expect(validator?.stateLabel).toBe('checking')
    expect(validator?.verdict).toBeNull()
  })

  it('reports the developer as needing attention when a diff was rejected on the way', () => {
    const roster = buildRoster(
      record({
        status: 'awaiting_review',
        patch: {
          unified_diff: '',
          changed_files: ['app.py'],
          finding_ids: [],
          explanation: 'x',
          validation_commands: [],
          edits: [],
        },
      }),
      [
        event({ agent: 'developer', event_type: 'agent_started' }),
        event({
          agent: 'developer',
          event_type: 'patch',
          level: 'warning',
          payload: { attempt: 1, reason: 'corrupt patch at line 10' },
        }),
        event({ agent: 'developer', event_type: 'patch', payload: { attempt: 2, changed_files: ['app.py'] } }),
        event({ agent: 'developer', event_type: 'agent_completed' }),
      ],
      false,
    )
    const developer = roster.find((snapshot) => snapshot.definition.id === 'developer')
    expect(developer?.state).toBe('attention')
    expect(developer?.headline).toContain('could not be used')
    expect(developer?.steps.map((step) => step.ok)).toEqual([false, true])
  })

  it('does not reveal the decision while a replay still waits for it', () => {
    const events = [event({ agent: 'reviewer', event_type: 'agent_started' })]
    const decided = record({
      status: 'completed',
      metrics: { review_decision: 'approve' } as RunRecord['metrics'],
    })
    const replayed = buildRoster(decided, events, true).at(-1)
    expect(replayed?.state).toBe('waiting')
    expect(replayed?.headline).not.toMatch(/approve/i)
  })

  it('does not keep waiting for a decision on a stopped run', () => {
    const events = [event({ agent: 'reviewer', event_type: 'agent_started' })]
    const reviewer = buildRoster(record({ status: 'cancelled' }), events, false).at(-1)
    expect(reviewer?.state).toBe('attention')
    expect(reviewer?.stateLabel).toBe('no decision')
  })

  it('gives the reason instead of a progress message when the run failed mid-step', () => {
    const roster = buildRoster(
      record({ status: 'failed', error: 'ConnectError: All connection attempts failed' }),
      [event({ agent: 'developer', event_type: 'agent_started' })],
      false,
    )
    const developer = roster.find((snapshot) => snapshot.definition.id === 'developer')
    expect(developer?.state).toBe('failed')
    expect(developer?.stateLabel).toBe('failed here')
    expect(developer?.headline).toContain('ConnectError')
  })

  it('says why the developer is trying again', () => {
    const retrying = (payload: Record<string, unknown>) =>
      buildRoster(
        record({ status: 'running' }),
        [
          event({ agent: 'developer', event_type: 'agent_started' }),
          event({ agent: 'developer', event_type: 'patch', payload }),
          event({ agent: 'developer', event_type: 'agent_started' }),
        ],
        true,
      ).find((snapshot) => snapshot.definition.id === 'developer')?.headline
    expect(retrying({ attempt: 1 })).toContain('sent back')
    expect(retrying({ attempt: 1, reason: 'corrupt patch' })).toContain('could not be used')
  })

  it('does not claim a first-time patch when validation sent earlier ones back', () => {
    const patch = {
      unified_diff: '',
      changed_files: ['app.py'],
      finding_ids: [],
      explanation: 'x',
      validation_commands: [],
      edits: [],
    }
    const roster = buildRoster(
      record({ status: 'awaiting_review', patch }),
      [
        event({ agent: 'developer', event_type: 'agent_started' }),
        event({ agent: 'developer', event_type: 'patch', payload: { attempt: 1 } }),
        event({ agent: 'developer', event_type: 'agent_completed' }),
        event({ agent: 'developer', event_type: 'agent_started' }),
        event({ agent: 'developer', event_type: 'patch', payload: { attempt: 2, reverted: true } }),
        event({ agent: 'developer', event_type: 'patch', payload: { attempt: 2 } }),
        event({ agent: 'developer', event_type: 'agent_completed' }),
      ],
      false,
    )
    const developer = roster.find((snapshot) => snapshot.definition.id === 'developer')
    expect(developer?.headline).toContain('on attempt 2')
    expect(developer?.stateLabel).toBe('2 attempts')
  })

  it('gives each agent a share of the run so the strip shows where the time went', () => {
    clock = 0
    const events = [
      event({ agent: 'architect', event_type: 'agent_started' }),
      event({ agent: 'architect', event_type: 'agent_completed' }),
      event({ agent: 'developer', event_type: 'agent_started' }),
      // the developer holds the baton for the rest of the run
      { ...event({ agent: 'developer', event_type: 'agent_completed' }), timestamp: new Date(11_000).toISOString() },
    ]
    // The architect holds 1s of agent work and the developer 8s, so the shares are
    // ninths: they divide the work, not the wall clock.
    const roster = buildRoster(record({ status: 'completed' }), events, false)
    const share = (id: string) => roster.find((s) => s.definition.id === id)?.share ?? 0
    expect(share('architect')).toBeCloseTo(1 / 9, 3)
    expect(share('developer')).toBeCloseTo(8 / 9, 3)
    expect(share('architect') + share('developer')).toBeCloseTo(1, 5)
    expect(agentWorkMs(roster)).toBe(9000)
  })

  it('does not let time spent waiting on a person count as agent work', () => {
    // A reviewer took 16 minutes to decide on one real run. Counting that as work made
    // every machine bar a sliver and hid what the strip exists to show.
    clock = 0
    const events = [
      event({ agent: 'developer', event_type: 'agent_started' }),
      { ...event({ agent: 'developer', event_type: 'agent_completed' }), timestamp: new Date(9_000).toISOString() },
      { ...event({ agent: 'reviewer', event_type: 'agent_started' }), timestamp: new Date(9_000).toISOString() },
      { ...event({ agent: 'reviewer', event_type: 'agent_completed' }), timestamp: new Date(969_000).toISOString() },
    ]
    const roster = buildRoster(record({ status: 'completed' }), events, false)
    const seat = (id: string) => roster.find((s) => s.definition.id === id)!

    expect(agentWorkMs(roster)).toBe(8000)
    expect(seat('developer').share).toBe(1)
    // The wait is still reported, it just does not compete for the bar.
    expect(seat('reviewer').share).toBe(0)
    expect(seat('reviewer').durationMs).toBe(960_000)
    expect(formatDuration(seat('reviewer').durationMs)).toBe('16m 0s')
  })
})

describe('selectedFindingIds', () => {
  it('reads the findings the security agent handed to the developer', () => {
    const ids = selectedFindingIds([
      event({ agent: 'security', payload: { selected_count: 2, selected_finding_ids: ['a', 'b'] } }),
    ])
    expect([...ids]).toEqual(['a', 'b'])
  })

  it('is empty when triage has not happened yet', () => {
    expect(selectedFindingIds([]).size).toBe(0)
  })
})

describe('describeCommand', () => {
  it('reduces a python -m invocation to the tool being run', () => {
    expect(describeCommand(['/long/path/.venv/bin/python', '-m', 'pytest', '-q'])).toBe('pytest -q')
  })

  it('keeps a plain executable but drops its directory', () => {
    expect(describeCommand(['/usr/bin/git', 'apply', '--check'])).toBe('git apply --check')
  })
})

describe('a model that does not answer', () => {
  const started = () => event({ agent: 'developer', event_type: 'agent_started' })
  const retry = () =>
    event({
      agent: 'developer',
      level: 'warning',
      payload: { recovery: 'retry', model: 'qwen', reason: 'qwen: Ollama is not reachable', call: 2, max_calls: 3 },
    })
  const fallback = () =>
    event({
      agent: 'developer',
      level: 'warning',
      payload: { recovery: 'fallback', model: 'qwen', next_model: 'spare', reason: 'qwen: Ollama is not reachable' },
    })
  const unavailable = () =>
    event({
      agent: 'developer',
      event_type: 'agent_completed',
      level: 'warning',
      payload: { recovery: 'unavailable', reason: 'qwen: Ollama is not reachable' },
    })
  const patched = (author: string) => [
    event({ agent: 'developer', event_type: 'patch', payload: { attempt: 1, author, changed_files: ['app.py'] } }),
    event({ agent: 'developer', event_type: 'agent_completed' }),
  ]
  const patch = (author: string) => ({
    unified_diff: '',
    changed_files: ['app.py'],
    finding_ids: [],
    explanation: '',
    validation_commands: [],
    edits: [],
    author,
  })
  const developerOf = (run: RunRecord, events: RunEvent[], live: boolean) => {
    const found = buildRoster(run, events, live).find((item) => item.definition.id === 'developer')
    if (!found) throw new Error('no developer')
    return found
  }

  it('says which call is next while the run is retrying', () => {
    const developer = developerOf(record(), [started(), retry()], true)
    expect(developer.state).toBe('working')
    expect(developer.stateLabel).toBe('retrying')
    expect(developer.headline).toContain('qwen did not answer')
    expect(developer.headline).toContain('call 2 of 3')
  })

  it('names the fallback model as soon as the run switches to it', () => {
    const developer = developerOf(record(), [started(), retry(), fallback()], true)
    expect(developer.stateLabel).toBe('fallback model')
    expect(developer.headline).toContain('Asking spare')
  })

  it('credits the patch to the model that wrote it', () => {
    const developer = developerOf(
      record({ status: 'completed', patch: patch('spare') }),
      [started(), fallback(), ...patched('spare')],
      false,
    )
    expect(developer.state).toBe('attention')
    expect(developer.headline).toContain('fallback model spare wrote it')
    expect(developer.steps.map((step) => step.label)).toEqual(['Switched to spare', 'attempt 1 · spare'])
  })

  it('does not call an outage a refused patch', () => {
    const developer = developerOf(
      record({ status: 'awaiting_review', model_error: 'qwen: Ollama is not reachable' }),
      [started(), retry(), unavailable()],
      false,
    )
    expect(developer.state).toBe('failed')
    expect(developer.stateLabel).toBe('no model')
    expect(developer.headline).toBe('No model could write a patch.')
    expect(developer.verdict?.detail).toContain('Ollama is not reachable')
  })

  it('forgets the outage once a later try succeeded', () => {
    const developer = developerOf(
      record({ status: 'completed', patch: patch('qwen') }),
      [started(), unavailable(), started(), ...patched('qwen')],
      false,
    )
    expect(developer.state).not.toBe('failed')
    expect(developer.headline).toBe('Patched 1 file first time.')
  })

  it('offers the reviewer a retry instead of a locked approval', () => {
    const review = {
      changed_files: [],
      explanation: '',
      validation_passed: false,
      validation_summary: 'qwen: Ollama is not reachable',
      can_approve: false,
      can_retry: true,
      revision_count: 0,
      requested_at: new Date(0).toISOString(),
    }
    const reviewer = buildRoster(
      record({ status: 'awaiting_review', review }),
      [event({ agent: 'reviewer', event_type: 'agent_started' })],
      false,
    ).at(-1)
    expect(reviewer?.steps.map((step) => step.label)).toEqual(['Try again', 'Close the run'])
  })

  it('keeps the earlier verdict when the repair found no model', () => {
    const events = [
      event({ agent: 'validator', event_type: 'agent_started' }),
      event({
        agent: 'validator',
        event_type: 'validation',
        level: 'warning',
        message: 'Validation failed: F821 app.py',
        payload: { passed: false },
      }),
      event({ agent: 'validator', event_type: 'agent_completed', level: 'warning' }),
    ]
    const validator = buildRoster(record({ status: 'awaiting_review' }), events, false).find(
      (item) => item.definition.id === 'validator',
    )
    expect(validator?.state).toBe('failed')
    expect(validator?.stateLabel).toBe('blocked')
    expect(validator?.headline).toBe('Validation failed: F821 app.py')
  })

  it('does not say you rejected a patch when you closed a run without one', () => {
    const metrics = { review_decision: 'reject' } as RunRecord['metrics']
    const reviewer = buildRoster(
      record({ status: 'completed', metrics }),
      [
        event({ agent: 'reviewer', event_type: 'agent_started', payload: { can_retry: true } }),
        event({ agent: 'reviewer', event_type: 'agent_completed', payload: { decision: 'reject' } }),
      ],
      false,
    ).at(-1)
    expect(reviewer?.stateLabel).toBe('closed')
    expect(reviewer?.headline).toBe('You closed the run without a patch.')
  })
})

describe('fix guides', () => {
  const scan = (level: RunEvent['level']) => [
    event({ agent: 'security', event_type: 'agent_started' }),
    event({ agent: 'security', payload: { scanner: 'bandit', count: 2, ok: true } }),
    event({ agent: 'security', event_type: 'finding', payload: { severity: 'medium' } }),
    event({ agent: 'security', level, payload: { guides: { a: ['bind-values'], b: [] } } }),
    event({ agent: 'security', event_type: 'agent_completed' }),
  ]
  const security = (events: RunEvent[]) =>
    buildRoster(record(), events, false).find((snapshot) => snapshot.definition.id === 'security')

  it('are listed after the scanners without being counted as one', () => {
    const card = security(scan('info'))

    expect(card?.steps.at(-1)).toMatchObject({ ok: true, label: 'fix guides', detail: 'for 1 of 2 findings' })
    expect(card?.headline).toContain('Ran 1 scanner.')
  })

  it('do not make the scan look incomplete when the search failed', () => {
    const card = security(scan('warning'))

    expect(card?.steps.at(-1)?.ok).toBe(false)
    expect(card?.headline).not.toContain('incomplete')
  })
})
