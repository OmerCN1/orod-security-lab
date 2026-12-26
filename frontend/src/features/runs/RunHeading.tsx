import { GitPullRequestDraft, Play, Square } from 'lucide-react'
import { StatusPill } from '../../components/StatusPill'
import type { RunRecord } from '../../types'
import { formatDuration } from '../agents/roster'
import { repositoryName, runSentence, when } from './runText'

export function RunHeading({
  run,
  live,
  workingAgent,
  workMs,
  replaying,
  canReplay,
  onStop,
  onReplay,
}: {
  run: RunRecord
  live: boolean
  workingAgent: string | null
  workMs: number
  replaying: boolean
  canReplay: boolean
  onStop: () => void
  onReplay: () => void
}) {
  const files = run.repository?.files.length ?? 0
  return (
    <div className="run-heading">
      <div className="min-w-0 flex-1 basis-[420px]">
        <h1 className="sign">{repositoryName(run.repository_url)}</h1>
        <p className="mt-1.5 text-[17px]">
          {replaying ? 'Replaying this run from its recorded events.' : runSentence(run, workingAgent)}
        </p>
        <p className="facts">
          <span>Started {when(run.created_at)}</span>
          {files > 0 && (
            <span>
              {files} {files === 1 ? 'file' : 'files'}
            </span>
          )}
          {workMs > 0 && <span className="num">{formatDuration(workMs)} of agent work</span>}
          <span>{run.model ?? 'Default model'}</span>
          <span title={run.id}>Run {run.id.slice(0, 8)}</span>
        </p>
      </div>
      <div className="flex flex-wrap items-center gap-x-4 gap-y-2.5">
        {!replaying && <StatusPill status={run.status} />}
        {live ? (
          <button type="button" className="button" onClick={onStop}>
            <Square size={13} fill="currentColor" /> Stop run
          </button>
        ) : (
          canReplay && (
            <button type="button" className="button" onClick={onReplay}>
              {replaying ? <Square size={13} fill="currentColor" /> : <Play size={14} fill="currentColor" />}
              {replaying ? 'Stop replay' : 'Replay run'}
            </button>
          )
        )}
        {run.pull_request && !replaying && (
          <a
            className="button button-solid"
            href={run.pull_request.url}
            target="_blank"
            rel="noreferrer"
          >
            <GitPullRequestDraft size={16} />
            Open {run.pull_request.draft ? 'draft PR' : 'PR'}
            {run.pull_request.number !== null && ` #${run.pull_request.number}`}
          </a>
        )}
      </div>
    </div>
  )
}
