import { useEffect, useMemo, useState } from 'react'
import { DiffViewer } from '../features/patch/DiffViewer'
import { FindingCard } from '../features/findings/FindingCard'
import { SEVERITY } from '../features/findings/severity'
import type { Finding, RunRecord } from '../types'

type Tab = 'findings' | 'patch'

function failedScanners(run: RunRecord): string {
  return (
    run.scanners
      .filter((item) => !item.ok)
      .map((item) => item.name)
      .join(', ') || 'a scanner'
  )
}

function FindingGroup({ title, note, findings }: { title: string; note: string; findings: Finding[] }) {
  if (findings.length === 0) return null
  return (
    <section className="finding-group">
      <header>
        <h2 className="sign">
          {title} <span className="num quiet font-medium">{findings.length}</span>
        </h2>
        <p className="quiet text-[15px]">{note}</p>
      </header>
      {[...findings]
        .sort((a, b) => SEVERITY[b.severity].level - SEVERITY[a.severity].level)
        .map((finding) => (
          <FindingCard key={finding.id} finding={finding} />
        ))}
    </section>
  )
}

/**
 * The run's deliverable: what was found, and what was changed.
 *
 * The tab is deliberately *not* switched when a patch arrives. Moving the view out from
 * under someone mid-read is how an earlier build lost their place.
 */
export function WorkPanel({
  run,
  ownedFindingIds,
}: {
  run: RunRecord
  ownedFindingIds: ReadonlySet<string>
}) {
  const changedFiles = useMemo(() => run.patch?.changed_files ?? [], [run.patch])
  const [tab, setTab] = useState<Tab>('findings')
  const [activeFile, setActiveFile] = useState<string | null>(null)

  useEffect(() => {
    setActiveFile((current) =>
      current && changedFiles.includes(current) ? current : (changedFiles[0] ?? null),
    )
  }, [changedFiles])

  // A new run starts on findings again; within one run the choice is the reader's.
  useEffect(() => setTab('findings'), [run.id])

  const owned = run.findings.filter((finding) => ownedFindingIds.has(finding.id))
  const manual = run.findings.filter((finding) => !ownedFindingIds.has(finding.id))
  const triaged = ownedFindingIds.size > 0 || run.status === 'completed'

  return (
    <section className="plate min-w-0">
      <div className="tabs" role="tablist">
        <button
          type="button"
          role="tab"
          className="tab"
          aria-selected={tab === 'findings'}
          onClick={() => setTab('findings')}
        >
          Findings <span className="num">{run.findings.length}</span>
        </button>
        <button
          type="button"
          role="tab"
          className="tab"
          aria-selected={tab === 'patch'}
          onClick={() => setTab('patch')}
        >
          Patch{' '}
          {changedFiles.length > 0 && (
            <span className="num">
              {changedFiles.length} {changedFiles.length === 1 ? 'file' : 'files'}
            </span>
          )}
        </button>
      </div>

      {tab === 'findings' ? (
        <div>
          {run.scan_complete === false && (
            <p className="notice notice-stop" role="status">
              Scan incomplete: {failedScanners(run)} failed. Findings from{' '}
              {run.scanners.filter((item) => !item.ok).length === 1 ? 'it' : 'them'} are missing, so
              this list is not a complete result.
            </p>
          )}
          {run.findings.length === 0 ? (
            <p className="empty">
              {run.scan_complete === false
                ? 'The scanners that did finish reported nothing.'
                : run.status === 'completed'
                  ? 'The scan finished and found no security problems.'
                  : 'Findings appear here when the scanners finish.'}
            </p>
          ) : triaged ? (
            <>
              <FindingGroup
                title="Handed to the Developer"
                note="OROD tries to fix these automatically."
                findings={owned}
              />
              <FindingGroup
                title="Left for you"
                note="There is no safe automatic fix for these."
                findings={manual}
              />
            </>
          ) : (
            <FindingGroup
              title="Found so far"
              note="The Security agent has not sorted these yet."
              findings={run.findings}
            />
          )}
        </div>
      ) : activeFile === null ? (
        <p className="empty">
          {run.status === 'queued' || run.status === 'running'
            ? 'The patch appears here once the Developer has written one.'
            : 'This run did not produce a patch.'}
        </p>
      ) : (
        <div>
          {run.patch?.explanation && (
            <p className="max-w-[80ch] px-[22px] pt-5">{run.patch.explanation}</p>
          )}
          {changedFiles.length > 1 && (
            <div className="file-tabs">
              {changedFiles.map((file) => (
                <button
                  key={file}
                  type="button"
                  className="file-tab"
                  aria-pressed={file === activeFile}
                  onClick={() => setActiveFile(file)}
                >
                  {file}
                </button>
              ))}
            </div>
          )}
          <DiffViewer runId={run.id} path={activeFile} patch={run.patch?.unified_diff ?? ''} />
        </div>
      )}
    </section>
  )
}
