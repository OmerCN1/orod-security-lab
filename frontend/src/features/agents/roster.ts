import type { ReviewDecision, RunEvent, RunRecord } from '../../types'

export type AgentId = 'architect' | 'security' | 'developer' | 'validator' | 'reviewer'

/** `working` is reserved for a run that is actually live — see `resolveState`. */
export type AgentState = 'idle' | 'working' | 'done' | 'attention' | 'failed' | 'waiting'

export interface AgentDefinition {
  id: AgentId
  name: string
  /** One sentence, shown before a run reaches this agent and in the detail panel. */
  purpose: string
  /** What it hands to the next agent, written on the connector. */
  handoff: string
}

export interface AgentStep {
  /** `null` renders as a neutral bullet — a step that neither passed nor failed. */
  ok: boolean | null
  label: string
  detail?: string
  meta?: string
  /** Marks a step that went out to the language model, which is worth seeing. */
  model?: boolean
}

export interface AgentSnapshot {
  definition: AgentDefinition
  state: AgentState
  /** Short status under the card, e.g. `4 findings`, `blocked`. */
  stateLabel: string
  /** A plain sentence about what this agent actually did, built from run data. */
  headline: string
  steps: AgentStep[]
  /** Set when the outcome needs a call-out below the steps. */
  verdict: { tone: 'bad' | 'wait'; title: string; detail: string } | null
  durationMs: number | null
  /** Share of the run's total span, 0–1. Drives the bar under each card. */
  share: number
  events: RunEvent[]
}

export const AGENTS: readonly AgentDefinition[] = [
  {
    id: 'architect',
    name: 'Architect',
    purpose: 'Reads the repository and lists its files and dependencies',
    handoff: 'files',
  },
  {
    id: 'security',
    name: 'Security',
    purpose: 'Runs the scanners and merges what they find',
    handoff: 'findings',
  },
  {
    id: 'developer',
    name: 'Developer',
    purpose: 'Writes a patch and applies it to a separate copy',
    handoff: 'patch',
  },
  {
    id: 'validator',
    name: 'Validator',
    purpose: 'Runs the checks before and after the patch, then scans again',
    handoff: 'verdict',
  },
  {
    id: 'reviewer',
    name: 'Reviewer',
    purpose: 'You. The run pauses here until you decide',
    handoff: '',
  },
]

const LIVE_STATUSES = new Set(['queued', 'running'])

/**
 * What the visible event stream says about one agent's lifecycle.
 *
 * Everything downstream keys off `finished`. An agent that has started and not yet
 * completed has no trustworthy output, so its card must not borrow the run record's
 * final answer — that is what makes both live runs and replays honest.
 */
interface Lifecycle {
  started: number
  completed: number
  pending: boolean
  finished: boolean
}

function lifecycleOf(events: RunEvent[], live: boolean): Lifecycle {
  const started = events.filter((event) => event.event_type === 'agent_started').length
  const completed = events.filter((event) => event.event_type === 'agent_completed').length
  const pending = started > completed
  // `started > completed` is normal even for a finished agent: runs recorded before
  // rejected attempts were completed have it. So once the run is no longer
  // live - nothing is in flight - any agent that reported a completion has finished.
  return { started, completed, pending, finished: completed > 0 && (!pending || !live) }
}

function num(payload: Record<string, unknown>, key: string): number | null {
  const value = payload[key]
  return typeof value === 'number' ? value : null
}

function str(payload: Record<string, unknown>, key: string): string | null {
  const value = payload[key]
  return typeof value === 'string' ? value : null
}

function plural(count: number, word: string): string {
  return `${count} ${word}${count === 1 ? '' : 's'}`
}

interface Context {
  run: RunRecord
  events: RunEvent[]
  life: Lifecycle
  live: boolean
}

function lastVerdict(events: RunEvent[]): RunEvent | undefined {
  return events.filter((event) => event.event_type === 'validation').at(-1)
}

/**
 * Derives one agent's state.
 *
 * Deriving it from the last event alone is what used to leave the developer pulsing
 * forever: its final event is an `agent_started`, because the run then paused for review
 * and nothing followed. So a pending agent is only ever `working` while the run is live;
 * otherwise it is called out as needing attention.
 */
function resolveState({ run, events, life, live }: Context, id: AgentId): AgentState {
  if (events.length === 0) return 'idle'

  if (id === 'reviewer') {
    // A pending review waits on a person, in a replay too. If the run ended meanwhile
    // (it was stopped), nobody is being waited for any more.
    if (life.pending) return live || run.status === 'awaiting_review' ? 'waiting' : 'attention'
    return run.metrics?.review_decision === 'reject' ? 'attention' : 'done'
  }

  if (life.pending && live) return 'working'

  if (id === 'validator' && life.finished) {
    const passed = run.validation?.passed ?? lastVerdict(events)?.payload.passed
    if (passed !== undefined) return passed === true ? 'done' : 'failed'
  }
  if (id === 'developer' && life.finished) {
    if (!run.patch) return 'failed'
    if (events.some((event) => event.event_type === 'patch' && event.level === 'warning')) {
      return 'attention'
    }
  }
  // Started, never completed, and nothing is running: say so rather than showing it busy.
  if (life.pending) return run.status === 'failed' ? 'failed' : 'attention'
  if (events.some((event) => event.level === 'error')) return 'failed'
  if (events.some((event) => event.level === 'warning')) return 'attention'
  return 'done'
}

function architect({ run, events, life }: Context): Partial<AgentSnapshot> {
  if (!life.finished) {
    return { stateLabel: 'reading', headline: 'Opening the repository and reading every file…' }
  }
  const done = events.find((event) => event.event_type === 'agent_completed')
  const files = run.repository?.files ?? []
  const steps = files.map((file) => ({
    ok: null,
    label: file.path,
    detail: `${file.size} bytes${file.language ? `, ${file.language}` : ''}`,
  }))
  if (done?.level === 'error') {
    // Not a Python repository: nothing downstream ran, and it must not read as clean.
    return {
      stateLabel: 'unsupported',
      headline: done.message,
      steps,
      verdict: {
        tone: 'bad',
        title: 'Not analysed',
        detail: 'OROD analyses Python repositories only, so no scanner looked at this code.',
      },
    }
  }
  const partial = events.find((event) => event.payload.partial === true)
  return {
    stateLabel: partial ? 'partly mapped' : 'mapped',
    headline: run.repository?.summary ?? done?.message ?? '',
    steps,
    verdict: partial ? { tone: 'wait', title: 'Only the Python part is analysed', detail: partial.message } : null,
  }
}

/** How many of the findings the Developer gets come with a fix guide. */
function guideStep(events: RunEvent[]): AgentStep | null {
  const event = events.find((item) => item.payload.guides !== undefined)
  if (!event) return null
  const perFinding = Object.values(event.payload.guides as Record<string, string[]>)
  return {
    ok: event.level === 'info',
    label: 'fix guides',
    detail: `for ${perFinding.filter((ids) => ids.length > 0).length} of ${plural(perFinding.length, 'finding')}`,
  }
}

function security({ events, life }: Context): Partial<AgentSnapshot> {
  // Counted from the visible stream rather than run.findings, so a partially revealed
  // run reports what is actually known at that point.
  const found = events.filter((event) => event.event_type === 'finding')
  const high = found.filter((event) => {
    const severity = str(event.payload, 'severity')
    return severity === 'high' || severity === 'critical'
  }).length

  const steps: AgentStep[] = events
    .filter((event) => str(event.payload, 'scanner') !== null)
    .map((event) => {
      const count = num(event.payload, 'count') ?? 0
      // A failed scanner reports zero findings too; it must not read as `clean`.
      const failed = event.payload.ok === false
      return {
        ok: !failed,
        label: str(event.payload, 'scanner') ?? 'scanner',
        detail: failed
          ? `failed${str(event.payload, 'error') ? ` — ${str(event.payload, 'error')}` : ''}`
          : count === 0
            ? 'clean'
            : plural(count, 'finding'),
      }
    })
  const failedScanners = steps.filter((step) => !step.ok).map((step) => step.label)
  const workedScanners = steps.length - failedScanners.length

  // Listed with the scanners but kept out of their count and of the completeness check.
  const guides = guideStep(events)
  const shown = guides ? [...steps, guides] : steps

  const triage = events.find((event) => num(event.payload, 'selected_count') !== null)
  const selected = triage ? num(triage.payload, 'selected_count') : null
  const manual = triage ? num(triage.payload, 'review_only_count') : null

  if (!life.finished) {
    return {
      stateLabel: steps.length > 0 ? `${steps.length} of 4` : 'scanning',
      headline:
        steps.length > 0
          ? `Ran ${plural(steps.length, 'scanner')} so far…`
          : 'Running bandit, semgrep, osv and the built-in pass…',
      steps: shown,
    }
  }

  if (failedScanners.length > 0) {
    const names = failedScanners.join(', ')
    return {
      stateLabel:
        workedScanners === 0
          ? 'scan failed'
          : found.length > 0
            ? `${plural(found.length, 'finding')} · incomplete`
            : 'incomplete',
      headline:
        workedScanners === 0
          ? `Every scanner failed (${names}), so nothing is known about this repository.`
          : `Scan incomplete: ${names} failed. ` +
            (found.length === 0
              ? `The other ${plural(workedScanners, 'scanner')} found nothing, which is not the same as clean.`
              : `The others found ${plural(found.length, 'problem')}` +
                (high > 0 ? `, ${high} of high severity.` : '.')),
      steps: shown,
      verdict: {
        tone: 'bad',
        title: workedScanners === 0 ? 'No scanner completed' : 'Scan incomplete',
        detail:
          `${names} did not finish, so ${failedScanners.length === 1 ? 'its' : 'their'} ` +
          'findings are missing from this run.',
      },
    }
  }

  return {
    stateLabel: found.length > 0 ? plural(found.length, 'finding') : 'all clear',
    headline:
      found.length === 0
        ? `Ran ${plural(steps.length, 'scanner')} and found nothing to fix.`
        : `Ran ${plural(steps.length, 'scanner')}. Found ${plural(found.length, 'problem')}` +
          (high > 0 ? `, ${high} of high severity.` : '.'),
    steps: shown,
    verdict:
      selected === null
        ? null
        : {
            tone: 'wait',
            title: `Handed on: ${plural(selected, 'finding')} to the Developer`,
            detail:
              manual && manual > 0
                ? `${manual} kept back for you — there is no safe automatic rewrite for ${manual === 1 ? 'it' : 'them'}.`
                : 'Nothing needed a human.',
          },
  }
}

/** A failed call to a model, as a step. The backend reports each one with a `recovery` kind. */
function outageStep(event: RunEvent): AgentStep | null {
  const detail = str(event.payload, 'reason') ?? undefined
  switch (str(event.payload, 'recovery')) {
    case 'retry':
      return { ok: false, label: `${str(event.payload, 'model')} did not answer`, detail, model: true }
    case 'fallback':
      return { ok: null, label: `Switched to ${str(event.payload, 'next_model')}`, detail, model: true }
    case 'unavailable':
      return { ok: false, label: 'No model answered', detail, model: true }
    default:
      return null
  }
}

/** What the Developer is doing right after a failed call, while the run is still going. */
function recoveryProgress(event: RunEvent): Pick<AgentSnapshot, 'stateLabel' | 'headline'> | null {
  const model = str(event.payload, 'model')
  switch (str(event.payload, 'recovery')) {
    case 'retry':
      return {
        stateLabel: 'retrying',
        headline: `${model} did not answer. Asking again, call ${num(event.payload, 'call')} of ${num(event.payload, 'max_calls')}…`,
      }
    case 'fallback':
      return {
        stateLabel: 'fallback model',
        headline: `${model} did not answer. Asking ${str(event.payload, 'next_model')} instead…`,
      }
    default:
      return null
  }
}

function developer({ run, events, life }: Context): Partial<AgentSnapshot> {
  // Older runs announced a reverted patch as a `patch` event; that is not an attempt.
  const attempts = events.filter(
    (event) => event.event_type === 'patch' && event.payload.reverted !== true,
  )
  const steps: AgentStep[] = events.flatMap((event) => {
    const outage = outageStep(event)
    if (outage) return [outage]
    if (!attempts.includes(event)) return []
    const attempt = num(event.payload, 'attempt')
    const reason = str(event.payload, 'reason')
    // Older runs did not record who wrote a patch; then it was the run's own model.
    const author = str(event.payload, 'author') ?? run.model
    const label = `attempt ${attempt ?? '?'}${author ? ` · ${author}` : ''}`
    return reason === null
      ? [{ ok: true, label, detail: event.message, model: true }]
      : [{ ok: false, label, detail: `rejected — ${reason}`, model: true }]
  })
  const latest = events.at(-1)

  if (!life.finished) {
    const waiting = latest && recoveryProgress(latest)
    if (waiting) return { ...waiting, steps }
    const current = attempts.length + 1
    const last = attempts.at(-1)
    const refused = last !== undefined && str(last.payload, 'reason') !== null
    return {
      stateLabel: 'thinking',
      headline:
        attempts.length === 0
          ? `Attempt 1 — asking ${run.model ?? 'the model'} for a patch…`
          : `Attempt ${current} — ${refused ? 'the previous patch could not be used' : 'the previous patch was sent back'}, trying again…`,
      steps,
    }
  }

  if (latest && str(latest.payload, 'recovery') === 'unavailable') {
    return {
      stateLabel: 'no model',
      headline: 'No model could write a patch.',
      steps,
      verdict: {
        tone: 'bad',
        title: 'No model answered.',
        detail: `${str(latest.payload, 'reason') ?? 'The reason was not recorded'}. The findings are kept and nothing was changed.`,
      },
    }
  }

  const rejected = attempts.filter((event) => str(event.payload, 'reason') !== null).length
  let headline = 'No patch was needed.'
  if (run.patch) {
    headline =
      rejected > 0
        ? `Took ${plural(attempts.length, 'attempt')} — ${rejected} could not be used. Patched ${plural(run.patch.changed_files.length, 'file')}.`
        : attempts.length > 1
          ? `Patched ${plural(run.patch.changed_files.length, 'file')} on attempt ${attempts.length}. ${attempts.length === 2 ? 'The first was' : `The first ${attempts.length - 1} were`} sent back.`
          : `Patched ${plural(run.patch.changed_files.length, 'file')} first time.`
  } else if (attempts.length > 0) {
    headline = `Tried ${plural(attempts.length, 'time')}. No usable patch came back.`
  }
  const author = run.patch?.author
  if (author && events.some((event) => str(event.payload, 'next_model') === author)) {
    headline += ` The fallback model ${author} wrote it, because the first choice did not answer.`
  }

  return {
    stateLabel: attempts.length > 1 ? plural(attempts.length, 'attempt') : 'patched',
    headline,
    steps,
    verdict:
      run.patch === null && attempts.length > 0
        ? {
            tone: 'bad',
            title: 'No patch was applied.',
            detail: 'Every answer from the model was refused before it touched a file, so nothing was changed.',
          }
        : null,
  }
}

function validator({ run, events, life }: Context): Partial<AgentSnapshot> {
  const verdict = lastVerdict(events)
  if (life.finished && !run.validation && verdict) {
    // The run dropped this verdict with its patch when a repair found no model. It still
    // happened, so it is told from the event.
    return { stateLabel: verdict.payload.passed === true ? 'all clear' : 'blocked', headline: verdict.message }
  }
  if (!life.finished || !run.validation) {
    return {
      stateLabel: 'checking',
      headline: 'Compiling, linting, re-scanning and running the tests…',
    }
  }
  const commands = run.validation.commands
  const failed = commands.filter((command) => command.return_code !== 0).length
  return {
    stateLabel: run.validation.passed ? 'all clear' : 'blocked',
    headline: run.validation.passed
      ? `All ${plural(commands.length, 'check')} passed. The patch is safe to ship.`
      : `Ran ${plural(commands.length, 'check')}. ${failed} failed.`,
    steps: commands.map((command) => ({
      ok: command.return_code === 0,
      label: describeCommand(command.argv),
      meta: `${command.duration_ms}ms`,
    })),
    verdict: run.validation.passed
      ? null
      : {
          tone: 'bad',
          title: 'Blocked.',
          detail: `${run.validation.summary} This gate is enforced in the graph and again in the API, so no request path can push a failing patch.`,
        },
  }
}

const DECISION_LABEL: Record<ReviewDecision, string> = {
  approve: 'approved',
  reject: 'rejected',
  regenerate: 'sent back',
  retry: 'asked again',
}

const DECISION_HEADLINE: Record<ReviewDecision, string> = {
  approve: 'You approved this patch.',
  reject: 'You rejected this patch.',
  regenerate: 'You sent this patch back for another attempt.',
  retry: 'You asked for another try after no model answered.',
}

function reviewer({ run, events, life, live }: Context): Partial<AgentSnapshot> {
  if (life.pending && run.status === 'awaiting_review' && run.review?.can_retry) {
    return {
      stateLabel: 'your turn',
      headline: 'There is no patch to judge, because no model answered.',
      steps: [
        { ok: null, label: 'Try again', detail: 'asks the model again, without a new scan' },
        { ok: null, label: 'Close the run', detail: 'ends it and keeps the findings' },
      ],
      verdict: {
        tone: 'wait',
        title: 'Waiting for you.',
        detail: 'Start the model or wait for it, then try again. This survives a backend restart.',
      },
    }
  }
  if (life.pending && run.status === 'awaiting_review' && run.review) {
    return {
      stateLabel: 'your turn',
      headline: 'Everything is parked until you decide. Nothing is pushed, nothing is lost.',
      steps: [
        {
          ok: run.review.can_approve,
          label: 'Approve',
          detail: run.review.can_approve
            ? 'opens a draft pull request'
            : 'locked — validation did not pass',
        },
        { ok: null, label: 'Send it back', detail: 'your note goes to the Developer, it tries again' },
        { ok: null, label: 'Reject', detail: 'closes the run and keeps the findings' },
      ],
      verdict: {
        tone: 'wait',
        title: 'Waiting for you.',
        detail:
          'The run stopped at a real interrupt in the pipeline. Its checkpoint is on disk, so this survives a backend restart.',
      },
    }
  }
  // Replay: the run record already holds the decision, but this event stream does not yet.
  if (life.pending) {
    return { stateLabel: live ? 'your turn' : 'no decision', headline: 'The patch waits for a decision.' }
  }
  const decision = run.metrics?.review_decision ?? null
  const asked = events.filter((event) => event.event_type === 'agent_started').at(-1)
  if (decision === 'reject' && asked?.payload.can_retry === true) {
    return { stateLabel: 'closed', headline: 'You closed the run without a patch.' }
  }
  return {
    stateLabel: decision ? DECISION_LABEL[decision] : 'not reached',
    headline: decision
      ? DECISION_HEADLINE[decision]
      : 'Everything is parked until you decide.',
    steps: [],
  }
}

/** Turns a validation argv into something readable: `python -m pytest -q` → `pytest -q`. */
export function describeCommand(argv: string[]): string {
  const moduleIndex = argv.indexOf('-m')
  if (moduleIndex >= 0 && argv[moduleIndex + 1]) return argv.slice(moduleIndex + 1).join(' ')
  const [head, ...rest] = argv
  return [head?.split('/').pop() ?? '', ...rest].join(' ').trim()
}

/**
 * The run ended while this agent was still working. Its in-progress sentence ("asking the
 * model…") would claim work that is no longer happening, so the reason replaces it.
 */
function interrupted({ run, life, live }: Context, id: AgentId): Partial<AgentSnapshot> {
  if (live || life.finished || !life.pending || id === 'reviewer') return {}
  if (run.status === 'failed') {
    return { stateLabel: 'failed here', headline: run.error ?? 'The run failed at this step.' }
  }
  if (run.status === 'cancelled') {
    return { stateLabel: 'stopped here', headline: 'The run was stopped during this step.' }
  }
  return {}
}

const BUILDERS: Record<AgentId, (context: Context) => Partial<AgentSnapshot>> = {
  architect,
  security,
  developer,
  validator,
  reviewer,
}

const EMPTY: Omit<AgentSnapshot, 'definition'> = {
  state: 'idle',
  stateLabel: 'not started',
  headline: '',
  steps: [],
  verdict: null,
  durationMs: null,
  share: 0,
  events: [],
}

/**
 * Builds the full roster for one run.
 *
 * Every sentence is derived from the run record or an event payload — nothing is
 * hard-coded per repository, so the strip reads the same for a demo fixture and a real
 * GitHub scan.
 *
 * `live` is passed in rather than read off the run so a replay can borrow it: replaying
 * a finished run is, for display purposes, exactly a live run with fewer events so far.
 */
export function buildRoster(
  run: RunRecord | null,
  events: RunEvent[],
  live: boolean,
): AgentSnapshot[] {
  // The denominator is agent *work*, not wall-clock. The reviewer's span is a person
  // thinking - it was 16 minutes on one real run - and counting it turns every machine
  // bar into a sliver, hiding the thing the strip exists to show.
  const durations = new Map<AgentId, number | null>(
    AGENTS.map((definition) => [
      definition.id,
      agentSpanMs(events.filter((event) => event.agent === definition.id)),
    ]),
  )
  const workMs = AGENTS.reduce(
    (total, definition) =>
      definition.id === 'reviewer' ? total : total + (durations.get(definition.id) ?? 0),
    0,
  )

  return AGENTS.map((definition) => {
    if (run === null) return { definition, ...EMPTY }
    const mine = events.filter((event) => event.agent === definition.id)
    // An agent with no events has not been reached. Without this the builders would
    // report their in-progress narrative ("Compiling, linting…") for an agent whose turn
    // has not come, which is exactly what a replay makes visible.
    if (mine.length === 0) return { definition, ...EMPTY }
    const context: Context = { run, events: mine, life: lifecycleOf(mine, live), live }
    const built = { ...BUILDERS[definition.id](context), ...interrupted(context, definition.id) }
    const durationMs = durations.get(definition.id) ?? null
    const counts = definition.id !== 'reviewer' && durationMs !== null && workMs > 0
    return {
      definition,
      ...EMPTY,
      ...built,
      state: resolveState(context, definition.id),
      durationMs,
      share: counts ? Math.min(1, durationMs / workMs) : 0,
      events: mine,
    }
  })
}

/** Total time the agents spent working, excluding any wait on a human decision. */
export function agentWorkMs(roster: AgentSnapshot[]): number {
  return roster.reduce(
    (total, snapshot) =>
      snapshot.definition.id === 'reviewer' ? total : total + (snapshot.durationMs ?? 0),
    0,
  )
}

/** True when the run itself is still executing, as opposed to paused or finished. */
export function isLive(run: RunRecord | null): boolean {
  return run !== null && LIVE_STATUSES.has(run.status)
}

/** The findings the Security agent handed to the Developer, from its triage event. */
export function selectedFindingIds(events: RunEvent[]): Set<string> {
  const triage = events.find((event) => Array.isArray(event.payload.selected_finding_ids))
  const ids = triage?.payload.selected_finding_ids
  return new Set(Array.isArray(ids) ? ids.filter((id): id is string => typeof id === 'string') : [])
}

function at(event: RunEvent): number {
  return new Date(event.timestamp).getTime()
}

export function totalSpanMs(events: RunEvent[]): number {
  if (events.length < 2) return 0
  return Math.max(0, at(events[events.length - 1]) - at(events[0]))
}

/**
 * How long this agent held the baton, measured from its first to its last event. An
 * agent with a single event has no measurable span, which is honest: the work took less
 * time than the clock can see.
 */
function agentSpanMs(events: RunEvent[]): number | null {
  if (events.length === 0) return null
  return Math.max(0, at(events[events.length - 1]) - at(events[0]))
}

export function formatDuration(ms: number | null): string {
  if (ms === null || ms === 0) return '—'
  if (ms < 1000) return `${ms}ms`
  if (ms < 60_000) return `${(ms / 1000).toFixed(2)}s`
  const minutes = Math.floor(ms / 60_000)
  return `${minutes}m ${Math.round((ms % 60_000) / 1000)}s`
}
