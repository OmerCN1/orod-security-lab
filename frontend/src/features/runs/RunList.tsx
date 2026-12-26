import { useState } from 'react'
import { RUN_SIGNAL } from '../../components/signal'
import type { RunSummary } from '../../types'
import { repositoryName, summaryLine, when } from './runText'

export function RunRows({
  runs,
  activeRunId,
  onSelect,
}: {
  runs: RunSummary[]
  activeRunId: string | null
  onSelect: (runId: string) => void
}) {
  return runs.map((summary) => (
    <button
      key={summary.id}
      type="button"
      className="run-row"
      aria-current={summary.id === activeRunId}
      onClick={() => onSelect(summary.id)}
    >
      <span
        className={`lamp lamp-${summary.scan_complete === false ? 'stop' : RUN_SIGNAL[summary.status]}`}
      />
      <span className="truncate font-medium" title={summary.repository_url}>
        {repositoryName(summary.owner_repo ?? summary.repository_url)}
      </span>
      <small className="flex justify-between gap-3">
        <span>{summaryLine(summary)}</span>
        <span className="num">{when(summary.created_at)}</span>
      </small>
    </button>
  ))
}

/** Past runs beside the open one; on narrow screens it folds behind a button. */
export function RunList(props: {
  runs: RunSummary[]
  activeRunId: string | null
  onSelect: (runId: string) => void
}) {
  const [open, setOpen] = useState(false)
  return (
    <nav className="runs" data-open={open} aria-label="Runs">
      <h2 className="runs-heading sign mb-2 px-3 text-[20px]">Runs</h2>
      <button
        type="button"
        className="runs-toggle button"
        aria-expanded={open}
        onClick={() => setOpen((current) => !current)}
      >
        {open ? 'Hide runs' : `All runs (${props.runs.length})`}
      </button>
      <div className="runs-list">
        <RunRows
          {...props}
          onSelect={(id) => {
            setOpen(false)
            props.onSelect(id)
          }}
        />
      </div>
    </nav>
  )
}
