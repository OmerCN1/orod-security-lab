import { useCallback, useEffect, useMemo, useState } from 'react'
import { X } from 'lucide-react'
import { getHealth, getModels, listRuns } from './api/client'
import { Masthead } from './components/Masthead'
import { AgentDetail } from './features/agents/AgentDetail'
import { RunLine } from './features/agents/RunLine'
import { agentWorkMs, buildRoster, isLive, selectedFindingIds } from './features/agents/roster'
import type { AgentId } from './features/agents/roster'
import { DecisionBar } from './features/patch/DecisionBar'
import { Home } from './features/runs/Home'
import { NewScanDialog } from './features/runs/NewScanDialog'
import { RunHeading } from './features/runs/RunHeading'
import { RunList } from './features/runs/RunList'
import { useReplay } from './features/runs/useReplay'
import { useRun } from './features/runs/useRun'
import { WorkPanel } from './panes/WorkPanel'
import type { HealthResponse, ModelOption, ReviewDecision, RunSummary } from './types'

const HISTORY_POLL_MS = 3000

export default function App() {
  const { run, events, error, busy, start, open, close, stop, review, dismissError } = useRun()
  const [health, setHealth] = useState<HealthResponse | null>(null)
  const [models, setModels] = useState<ModelOption[]>([])
  const [runs, setRuns] = useState<RunSummary[]>([])
  const [scanOpen, setScanOpen] = useState(false)
  const [selectedAgent, setSelectedAgent] = useState<AgentId>('architect')

  const refreshHistory = useCallback(() => {
    listRuns().then(setRuns).catch(() => undefined)
  }, [])

  useEffect(() => {
    getHealth().then(setHealth).catch(() => setHealth(null))
    getModels().then(setModels).catch(() => setModels([]))
    refreshHistory()
  }, [refreshHistory])

  // The history list is a projection of run state, so refresh it whenever this run moves.
  useEffect(() => {
    if (run) refreshHistory()
  }, [run?.id, run?.status, refreshHistory, run])

  // Leaving a run closes its event stream, so while anything is still running the list
  // has to ask. It stops asking as soon as nothing is.
  const anyRunning = runs.some((item) => item.status === 'queued' || item.status === 'running')
  useEffect(() => {
    if (!anyRunning) return
    const timer = window.setInterval(refreshHistory, HISTORY_POLL_MS)
    return () => window.clearInterval(timer)
  }, [anyRunning, refreshHistory])

  const live = isLive(run)
  const replay = useReplay(events, live)
  const visibleEvents = replay.events
  const moving = live || replay.playing

  const roster = useMemo(
    () => buildRoster(run, visibleEvents, moving),
    [run, visibleEvents, moving],
  )
  const ownedFindingIds = useMemo(() => selectedFindingIds(events), [events])
  const selected = roster.find((snapshot) => snapshot.definition.id === selectedAgent) ?? roster[0]
  const working = roster.find((snapshot) => snapshot.state === 'working')

  // Follow the run: the agent that is working, or the one that needs a decision.
  useEffect(() => {
    const active = roster.find(
      (snapshot) => snapshot.state === 'working' || snapshot.state === 'waiting',
    )
    if (active) setSelectedAgent(active.definition.id)
  }, [roster])

  const handleStart = (target: string, model: string | null, trusted: boolean) => {
    setScanOpen(false)
    setSelectedAgent('architect')
    void start(target, model, trusted)
  }
  const handleOpen = (id: string) => {
    setSelectedAgent('architect')
    window.scrollTo({ top: 0 })
    void open(id)
  }
  const handleDecide = (decision: ReviewDecision, feedback?: string) => {
    void review(decision, feedback)
  }

  return (
    <div className="flex min-h-screen flex-col">
      <Masthead
        health={health}
        onHome={close}
        onNewScan={run ? () => setScanOpen(true) : null}
      />

      {error && (
        <div className="alert" role="alert">
          <span className="min-w-0 flex-1">{error}</span>
          <button type="button" className="icon-button" onClick={dismissError} aria-label="Dismiss error">
            <X size={18} />
          </button>
        </div>
      )}

      {run ? (
        <div className="frame">
          <RunList runs={runs} activeRunId={run.id} onSelect={handleOpen} />
          <main className="flex min-w-0 flex-col gap-6">
            <RunHeading
              run={run}
              live={live}
              workingAgent={working?.definition.name ?? null}
              workMs={agentWorkMs(roster)}
              replaying={replay.playing}
              canReplay={replay.canReplay}
              onStop={() => void stop()}
              onReplay={replay.toggle}
            />
            <RunLine
              roster={roster}
              events={visibleEvents}
              live={moving}
              awaitingReview={run.status === 'awaiting_review'}
              selected={selected.definition.id}
              onSelect={setSelectedAgent}
            />
            <div className="work">
              <WorkPanel run={run} ownedFindingIds={ownedFindingIds} />
              <AgentDetail snapshot={selected} />
            </div>
            {run.status === 'awaiting_review' && run.review && !replay.playing && (
              <DecisionBar review={run.review} busy={busy} onDecide={handleDecide} />
            )}
          </main>
        </div>
      ) : (
        <div className="frame frame-single">
          <Home runs={runs} models={models} busy={busy} onStart={handleStart} onOpen={handleOpen} />
        </div>
      )}

      <NewScanDialog
        open={scanOpen}
        models={models}
        busy={busy}
        onStart={handleStart}
        onClose={() => setScanOpen(false)}
      />
    </div>
  )
}
