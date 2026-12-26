import { useEffect, useState } from 'react'
import { Check, Dot, X } from 'lucide-react'
import { formatDuration } from './roster'
import type { AgentSnapshot, AgentStep } from './roster'
import type { RunEvent } from '../../types'

function StepRow({ step }: { step: AgentStep }) {
  return (
    <li>
      {step.ok === null ? (
        <Dot size={16} className="quiet" aria-hidden />
      ) : step.ok ? (
        <Check size={16} strokeWidth={2.8} className="tone-go" aria-label="Passed" />
      ) : (
        <X size={16} strokeWidth={2.8} className="tone-stop" aria-label="Failed" />
      )}
      <div className="min-w-0">
        <p className="font-medium">{step.label}</p>
        {step.detail && <p className="quiet">{step.detail}</p>}
      </div>
      <span className="num quiet">{step.meta}</span>
    </li>
  )
}

function timeOf(event: RunEvent): string {
  return new Date(event.timestamp).toLocaleTimeString([], { hour12: false })
}

const EVENT_TONE: Record<RunEvent['level'], string> = {
  debug: 'quiet',
  info: '',
  warning: 'tone-hold',
  error: 'tone-stop',
}

export function AgentDetail({ snapshot }: { snapshot: AgentSnapshot }) {
  const [logOpen, setLogOpen] = useState(false)
  const { definition, verdict } = snapshot
  const share = Math.round(snapshot.share * 100)

  // A different agent is a different story; collapse the log again when it changes.
  useEffect(() => setLogOpen(false), [definition.id])

  return (
    <aside className="plate sheet" aria-label={`${definition.name} details`}>
      <h2 className="sign">{definition.name}</h2>
      <p className="quiet mt-1 text-[15px]">{definition.purpose}.</p>

      {Boolean(snapshot.durationMs) && definition.id !== 'reviewer' && (
        <p className="num mt-2 text-[15px]">
          {formatDuration(snapshot.durationMs)}
          {share > 0 && `, ${share}% of the agents’ time`}
        </p>
      )}

      {snapshot.events.length === 0 && (
        <p className="mt-4 text-[15px]">The run has not reached this agent.</p>
      )}
      {snapshot.headline && <p className="mt-4">{snapshot.headline}</p>}

      {verdict && (
        <div className={`notice notice-${verdict.tone === 'bad' ? 'stop' : 'hold'} !mx-0`}>
          <b className="font-semibold">{verdict.title}</b>
          <p className="mt-0.5">{verdict.detail}</p>
        </div>
      )}

      {snapshot.steps.length > 0 && (
        <ul className="steps">
          {snapshot.steps.map((step, index) => (
            <StepRow key={`${step.label}-${index}`} step={step} />
          ))}
        </ul>
      )}

      {snapshot.events.length > 0 && (
        <div className="mt-4 text-[15px]">
          <button
            type="button"
            className="link font-semibold"
            aria-expanded={logOpen}
            onClick={() => setLogOpen((open) => !open)}
          >
            {logOpen ? 'Hide event log' : `Show event log (${snapshot.events.length})`}
          </button>
          {logOpen && (
            <ol className="log">
              {snapshot.events.map((event) => (
                <li key={event.event_id}>
                  <span className="num quiet">{timeOf(event)}</span>
                  <span className={EVENT_TONE[event.level]}>{event.message}</span>
                </li>
              ))}
            </ol>
          )}
        </div>
      )}
    </aside>
  )
}
