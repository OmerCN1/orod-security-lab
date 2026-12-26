import { Check, GitPullRequestDraft, Lock, Minus, Pause, X } from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import type { Signal } from '../../components/signal'
import type { RunEvent } from '../../types'
import { countReturns, handoffs, terminusOf } from './line'
import type { TerminusState } from './line'
import { AGENTS, formatDuration } from './roster'
import type { AgentId, AgentSnapshot, AgentState } from './roster'

const SIGNAL: Record<AgentState, Signal> = {
  idle: 'idle',
  working: 'move',
  waiting: 'hold',
  done: 'go',
  attention: 'hold',
  failed: 'stop',
}

/** Lamps carry a glyph as well as a colour, so state never depends on colour alone. */
const GLYPH: Record<AgentState, LucideIcon | null> = {
  idle: null,
  working: null,
  waiting: Pause,
  done: Check,
  attention: Minus,
  failed: X,
}

const TERMINUS_SIGNAL: Record<TerminusState, Signal> = {
  idle: 'idle',
  locked: 'stop',
  ready: 'hold',
  opening: 'move',
  opened: 'go',
  closed: 'idle',
}

function Return({ count, far = false }: { count: number; far?: boolean }) {
  if (count === 0) return null
  return (
    <span className={`return ${far ? 'return-far' : ''}`}>
      <span>
        {far ? 'You sent it back' : 'Sent back'} {count === 1 ? 'once' : `${count} times`}
      </span>
    </span>
  )
}

/**
 * The run as one line: five stations and the pull request at the end of it.
 *
 * Track is solid only where something has travelled, and the bar before the last stop is
 * the publishing rule itself: red while validation blocks the patch, amber while it
 * waits for a person.
 */
export function RunLine({
  roster,
  events,
  live,
  awaitingReview,
  selected,
  onSelect,
}: {
  roster: AgentSnapshot[]
  events: RunEvent[]
  live: boolean
  awaitingReview: boolean
  selected: AgentId
  onSelect: (id: AgentId) => void
}) {
  const labels = handoffs(events)
  const returns = countReturns(events)
  const terminus = terminusOf(events, live, live || awaitingReview)
  const TerminusIcon = terminus.state === 'locked' ? Lock : GitPullRequestDraft
  const spacing =
    returns.fromReviewer > 0 ? 'line-returns-far' : returns.fromValidator > 0 ? 'line-returns' : ''

  return (
    <ol className={`line ${spacing}`} aria-label="Progress of this run">
      {roster.map((snapshot, index) => {
        const { definition, state } = snapshot
        const next = roster[index + 1]
        const Glyph = GLYPH[state]
        const passed = next ? next.state !== 'idle' : terminus.state === 'opened'
        const moving = next ? next.state === 'working' : terminus.state === 'opening'
        return (
          <li key={definition.id} className="station">
            <span className="station-lamp" data-signal={SIGNAL[state]}>
              {Glyph && <Glyph size={14} strokeWidth={3.6} aria-hidden />}
            </span>
            <span className="track" data-passed={passed} data-moving={moving}>
              {passed && labels[definition.id] && (
                <span className="track-label">{labels[definition.id]}</span>
              )}
            </span>
            {definition.id === 'developer' && (
              <>
                <Return count={returns.fromValidator} />
                <Return count={returns.fromReviewer} far />
              </>
            )}
            <button
              type="button"
              className="station-body"
              aria-pressed={selected === definition.id}
              onClick={() => onSelect(definition.id)}
            >
              <span className="station-name sign">{definition.name}</span>
              <span className={`station-state sentence tone-${SIGNAL[state]}`}>
                {snapshot.stateLabel}
              </span>
              <span className="station-text">{snapshot.headline || `${definition.purpose}.`}</span>
              {Boolean(snapshot.durationMs) && definition.id !== 'reviewer' && (
                <span className="station-time num">{formatDuration(snapshot.durationMs)}</span>
              )}
            </button>
          </li>
        )
      })}
      <li className="station">
        {(terminus.state === 'locked' || terminus.state === 'ready') && (
          <span className="stop-bar" data-signal={TERMINUS_SIGNAL[terminus.state]} aria-hidden />
        )}
        <span
          className="station-lamp terminus-lamp"
          data-signal={TERMINUS_SIGNAL[terminus.state]}
        >
          {terminus.state !== 'idle' && terminus.state !== 'closed' && (
            <TerminusIcon size={14} strokeWidth={2.8} aria-hidden />
          )}
        </span>
        <div className="station-body">
          <span className="station-name sign">{terminus.title}</span>
          <span className="station-text">{terminus.detail}</span>
        </div>
      </li>
    </ol>
  )
}

/**
 * The same line on the home page, as an example rather than a report: every check clears
 * and the run comes to rest at the person, with the last track still barred.
 */
export function ExampleLine() {
  return (
    <ol className="line line-example" aria-label="How a run works">
      {AGENTS.map((definition, index) => {
        const waits = definition.id === 'reviewer'
        const Glyph = waits ? Pause : Check
        return (
          <li
            key={definition.id}
            className="station"
            style={{ '--stop': index } as React.CSSProperties}
          >
            <span className="station-lamp" data-signal={waits ? 'hold' : 'go'}>
              <Glyph size={14} strokeWidth={3.6} aria-hidden />
            </span>
            <span className="track" data-passed={!waits}>
              {definition.handoff && <span className="track-label">{definition.handoff}</span>}
            </span>
            <div className="station-body">
              <span className="station-name sign">{definition.name}</span>
              <span className="station-text">{definition.purpose}.</span>
            </div>
          </li>
        )
      })}
      <li className="station">
        <span className="stop-bar" data-signal="hold" aria-hidden />
        <span className="station-lamp terminus-lamp" />
        <div className="station-body">
          <span className="station-name sign">Draft PR</span>
          <span className="station-text">
            Opens only after the checks pass and you approve. OROD never merges.
          </span>
        </div>
      </li>
    </ol>
  )
}
