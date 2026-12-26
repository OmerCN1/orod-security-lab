import type { RunStatus } from '../types'
import { RUN_SIGNAL } from './signal'

const LABELS: Record<RunStatus, string> = {
  queued: 'queued',
  running: 'running',
  awaiting_review: 'needs review',
  completed: 'completed',
  failed: 'failed',
  cancelled: 'cancelled',
}

export function StatusPill({ status }: { status: RunStatus }) {
  return (
    <span className="inline-flex shrink-0 items-center gap-2.5 font-semibold">
      <span className={`lamp lamp-${RUN_SIGNAL[status]}`} />
      <span className="sentence inline-block">{LABELS[status]}</span>
    </span>
  )
}
