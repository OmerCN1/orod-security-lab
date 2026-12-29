import { describe, expect, it } from 'vitest'
import fixture from './__fixtures__/paused-run.json'
import type { RunEvent } from '../../types'
import { countReturns, handoffs, terminusOf } from './line'

let sequence = 0
function event(agent: string, type: string, payload: Record<string, unknown> = {}): RunEvent {
  sequence += 1
  return {
    schema_version: '1.0',
    event_id: `event-${sequence}`,
    sequence,
    run_id: 'run',
    timestamp: new Date(sequence * 1000).toISOString(),
    agent,
    event_type: type,
    level: 'info',
    message: `${agent} ${type}`,
    payload,
  }
}

const refused = () => [
  event('developer', 'agent_started'),
  event('validator', 'validation', { passed: false }),
]
const passed = () => [
  event('developer', 'agent_started'),
  event('validator', 'validation', { passed: true }),
]

describe('patches sent back', () => {
  it('counts a refusal only when the developer starts again', () => {
    expect(countReturns(refused())).toEqual({ fromValidator: 0, fromReviewer: 0 })
    expect(countReturns([...refused(), ...passed()])).toEqual({ fromValidator: 1, fromReviewer: 0 })
  })

  it('attributes a regeneration to the reviewer even after a failed validation', () => {
    const events = [
      ...refused(),
      event('reviewer', 'agent_started', { validation_passed: false }),
      event('reviewer', 'agent_completed', { decision: 'regenerate' }),
      ...passed(),
    ]
    expect(countReturns(events)).toEqual({ fromValidator: 0, fromReviewer: 1 })
  })

  it('does not count a diff that never reached the validator', () => {
    const events = [
      event('developer', 'agent_started'),
      event('developer', 'patch', { attempt: 1, reason: 'corrupt patch' }),
      ...passed(),
    ]
    expect(countReturns(events)).toEqual({ fromValidator: 0, fromReviewer: 0 })
  })
})

describe('the way to a pull request', () => {
  it('is locked for a recorded run whose validation failed', () => {
    const events = fixture.events as unknown as RunEvent[]
    expect(terminusOf(events, false, true).state).toBe('locked')
    expect(handoffs(events)).toMatchObject({ security: '3 findings', validator: 'failed' })
  })

  it('waits for approval once validation passed', () => {
    const events = [...passed(), event('reviewer', 'agent_started', { validation_passed: true })]
    expect(terminusOf(events, false, true).state).toBe('ready')
  })

  it('does not invite an approval on a run that was stopped during review', () => {
    const events = [...passed(), event('reviewer', 'agent_started', { validation_passed: true })]
    expect(terminusOf(events, false, false).state).toBe('closed')
  })

  it('is idle again while a sent-back patch is being rewritten', () => {
    const events = [
      event('reviewer', 'agent_started', { validation_passed: true }),
      event('reviewer', 'agent_completed', { decision: 'regenerate' }),
      event('developer', 'agent_started'),
    ]
    expect(terminusOf(events, true, true).state).toBe('idle')
  })

  it('names the pull request that was opened', () => {
    const events = [event('reviewer', 'pull_request', { url: 'https://example.test/1', number: 1 })]
    expect(terminusOf(events, false, false)).toMatchObject({ state: 'opened', title: 'Draft PR #1' })
  })

  it('gives the reason when publishing produced no pull request', () => {
    expect(terminusOf([event('reviewer', 'pull_request')], false, false)).toMatchObject({
      state: 'closed',
      detail: 'reviewer pull_request',
    })
  })

  it('never promises a pull request for a run that ended early', () => {
    expect(terminusOf([event('security', 'agent_completed')], false, false).state).toBe('closed')
    expect(terminusOf([], false, false).state).toBe('idle')
  })
})

describe('a run without a model', () => {
  const waiting = () => event('reviewer', 'agent_started', { validation_passed: false, can_retry: true })

  it('does not claim that a patch failed validation', () => {
    const terminus = terminusOf([waiting()], false, true)
    expect(terminus.state).toBe('locked')
    expect(terminus.detail).toBe('No model answered, so there is no patch.')
  })

  it('does not say you rejected a patch that never existed', () => {
    const closed = event('reviewer', 'agent_completed', { decision: 'reject' })
    expect(terminusOf([waiting(), closed], false, false).detail).toBe('No model answered, so there is no patch.')
  })

  it('does not count a retry as a patch that was sent back', () => {
    const events = [
      event('developer', 'agent_started'),
      waiting(),
      event('reviewer', 'agent_completed', { decision: 'retry' }),
      event('developer', 'agent_started'),
    ]
    expect(countReturns(events)).toEqual({ fromValidator: 0, fromReviewer: 0 })
  })
})
