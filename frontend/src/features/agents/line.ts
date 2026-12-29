import type { RunEvent } from '../../types'
import type { AgentId } from './roster'

/**
 * What the line diagram shows between and beyond the stations: how much was handed on,
 * how often a patch was sent back, and whether the way to a pull request is open.
 *
 * Everything is read from the visible events and never from the run record, so a replay
 * cannot show an outcome before the event that produced it.
 */

export interface Returns {
  /** Patches the Validator refused and the Developer then attempted again. */
  fromValidator: number
  /** Patches a person sent back with feedback. */
  fromReviewer: number
}

export type TerminusState = 'idle' | 'locked' | 'ready' | 'opening' | 'opened' | 'closed'

export interface Terminus {
  state: TerminusState
  title: string
  detail: string
}

function plural(count: number, word: string): string {
  return `${count} ${word}${count === 1 ? '' : 's'}`
}

function findLast(
  events: RunEvent[],
  matches: (event: RunEvent) => boolean,
): RunEvent | undefined {
  return [...events].reverse().find(matches)
}

/** The label on the track leaving each station, or `null` while nothing has left it. */
export function handoffs(events: RunEvent[]): Partial<Record<AgentId, string>> {
  const result: Partial<Record<AgentId, string>> = {}

  const surveyed = findLast(
    events,
    (event) => event.agent === 'architect' && typeof event.payload.files === 'number',
  )
  if (surveyed) result.architect = plural(surveyed.payload.files as number, 'file')

  const triage = findLast(events, (event) => typeof event.payload.selected_count === 'number')
  if (triage) result.security = plural(triage.payload.selected_count as number, 'finding')

  const patch = findLast(
    events,
    (event) => event.event_type === 'patch' && Array.isArray(event.payload.changed_files),
  )
  if (patch) {
    result.developer = `${plural((patch.payload.changed_files as unknown[]).length, 'file')} changed`
  }

  const verdict = findLast(events, (event) => event.event_type === 'validation')
  if (verdict) result.validator = verdict.payload.passed === true ? 'passed' : 'failed'

  return result
}

export function countReturns(events: RunEvent[]): Returns {
  const returns: Returns = { fromValidator: 0, fromReviewer: 0 }
  // Where the patch was last refused. It only counts as sent back once the Developer
  // actually starts again; the final refusal of a run goes nowhere.
  let refusedBy: keyof Returns | null = null
  for (const event of events) {
    if (event.event_type === 'validation') {
      refusedBy = event.payload.passed === true ? null : 'fromValidator'
    } else if (event.agent === 'reviewer' && event.event_type === 'agent_completed') {
      refusedBy = event.payload.decision === 'regenerate' ? 'fromReviewer' : null
    } else if (event.agent === 'developer' && event.event_type === 'agent_started' && refusedBy) {
      returns[refusedBy] += 1
      refusedBy = null
    }
  }
  return returns
}

/**
 * `decidable` says whether a decision can still be made: a run stopped during review ends
 * with the same pending review event as one that is waiting for you.
 */
export function terminusOf(events: RunEvent[], live: boolean, decidable: boolean): Terminus {
  const published = findLast(events, (event) => event.event_type === 'pull_request')
  if (published) {
    if (typeof published.payload.url !== 'string') {
      return { state: 'closed', title: 'No pull request', detail: published.message }
    }
    const number = published.payload.number
    return {
      state: 'opened',
      title: `Draft PR${typeof number === 'number' ? ` #${number}` : ''}`,
      detail: 'Open on GitHub as a draft. OROD never merges it.',
    }
  }

  const review = findLast(
    events,
    (event) =>
      event.agent === 'reviewer' &&
      (event.event_type === 'agent_started' || event.event_type === 'agent_completed'),
  )
  // Closing or leaving a round that never had a patch is not a verdict on one.
  const asked = findLast(
    events,
    (event) => event.agent === 'reviewer' && event.event_type === 'agent_started',
  )
  const noModel = 'No model answered, so there is no patch.'
  if (review?.event_type === 'agent_completed') {
    if (review.payload.decision === 'reject' && asked?.payload.can_retry === true) {
      return { state: 'closed', title: 'No pull request', detail: noModel }
    }
    if (review.payload.decision === 'reject') {
      return { state: 'closed', title: 'No pull request', detail: 'You rejected the patch.' }
    }
    if (review.payload.decision === 'approve' && live) {
      return { state: 'opening', title: 'Draft PR', detail: 'Opening on GitHub.' }
    }
  }
  // A review that was sent back is over; only one with no later work is still waiting.
  if (review?.event_type === 'agent_started' && decidable) {
    if (review.payload.can_retry === true) {
      return { state: 'locked', title: 'Draft PR locked', detail: noModel }
    }
    return review.payload.validation_passed === true
      ? { state: 'ready', title: 'Draft PR', detail: 'Opens when you approve the patch.' }
      : { state: 'locked', title: 'Draft PR locked', detail: 'The patch did not pass validation.' }
  }

  if (!live && events.some((event) => event.agent !== 'system')) {
    return { state: 'closed', title: 'No pull request', detail: 'The run ended before publishing.' }
  }
  return { state: 'idle', title: 'Draft PR', detail: 'Opens only after a passed check and your approval.' }
}
