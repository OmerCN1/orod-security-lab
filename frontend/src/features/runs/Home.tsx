import type { ModelOption, RunSummary } from '../../types'
import { ExampleLine } from '../agents/RunLine'
import { RunRows } from './RunList'
import { ScanForm } from './ScanForm'

export function Home({
  runs,
  models,
  busy,
  onStart,
  onOpen,
}: {
  runs: RunSummary[]
  models: ModelOption[]
  busy: boolean
  onStart: (target: string, model: string | null, trusted: boolean) => void
  onOpen: (runId: string) => void
}) {
  return (
    <main className="home">
      <div className="home-top">
        <div>
          <h1 className="sign">Finds the security hole, writes the fix, waits for your signal.</h1>
          <p className="mt-6 max-w-[54ch] text-[19px] leading-[1.5]">
            OROD scans a Python repository, patches what it can and proves the patch against the
            original code. A draft pull request opens only when you approve it.
          </p>
        </div>
        <div className="plate p-7">
          <ScanForm models={models} busy={busy} onStart={onStart} />
        </div>
      </div>

      <ExampleLine />

      {runs.length > 0 && (
        <section className="mt-12 pb-8">
          <h2 className="sign mb-3 text-[24px]">Recent runs</h2>
          <div className="home-runs -mx-3">
            <RunRows runs={runs.slice(0, 8)} activeRunId={null} onSelect={onOpen} />
          </div>
        </section>
      )}
    </main>
  )
}
