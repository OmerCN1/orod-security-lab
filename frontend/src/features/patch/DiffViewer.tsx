import { useEffect, useState } from 'react'
import ReactDiffViewer, { DiffMethod } from 'react-diff-viewer-continued'
import { getFileContent } from '../../api/client'
import { useMediaQuery } from '../../components/useMediaQuery'
import { undoPatch } from './baseSide'

const added = (strength: number) =>
  `color-mix(in srgb, var(--go-lamp) ${strength}%, var(--plate))`
const removed = (strength: number) =>
  `color-mix(in srgb, var(--stop-lamp) ${strength}%, var(--plate))`

/**
 * The diff library styles through emotion rather than CSS classes. Its colours point at
 * the tokens in index.css, so one definition follows both themes.
 */
const diffStyles = {
  variables: {
    dark: {
      diffViewerBackground: 'var(--plate)',
      diffViewerColor: 'var(--ink)',
      diffViewerTitleBackground: 'var(--plate)',
      diffViewerTitleColor: 'var(--ink)',
      diffViewerTitleBorderColor: 'var(--rule)',
      addedBackground: added(13),
      addedColor: 'var(--ink)',
      removedBackground: removed(12),
      removedColor: 'var(--ink)',
      wordAddedBackground: added(36),
      wordRemovedBackground: removed(32),
      gutterBackground: 'var(--plate-2)',
      gutterColor: 'var(--muted)',
      addedGutterBackground: added(24),
      addedGutterColor: 'var(--ink)',
      removedGutterBackground: removed(22),
      removedGutterColor: 'var(--ink)',
      highlightBackground: 'var(--plate-2)',
      codeFoldBackground: 'var(--plate-2)',
      codeFoldGutterBackground: 'var(--plate-2)',
      codeFoldContentColor: 'var(--muted)',
      emptyLineBackground: 'var(--plate)',
    },
  },
  titleBlock: { padding: '9px 14px' },
  line: { fontSize: '13px', lineHeight: '1.65' },
  gutter: { minWidth: '40px', width: '40px', padding: '0 8px' },
  // The library floors `.diff-container` at `min-width: 1000px`, which is wider than the
  // work column. Its own `width: 100%` never wins, so the "after" side was clipped at the
  // panel edge with the only horizontal scrollbar stranded at the bottom of a tall diff.
  // Releasing the floor lets the fixed layout share the real width between the two sides.
  diffContainer: { minWidth: 0, width: '100%', tableLayout: 'fixed' as const },
  contentText: { fontFamily: 'var(--code)',  wordBreak: 'break-word' as const, whiteSpace: 'pre-wrap' as const },
}

const titleStyle = { fontFamily: 'var(--sans)', fontSize: '15px', fontWeight: 600 }

export function DiffViewer({
  runId,
  path,
  patch,
}: {
  runId: string
  path: string
  patch: string
}) {
  const [sides, setSides] = useState<{ base: string; working: string } | null>(null)
  const [error, setError] = useState<string | null>(null)
  const wide = useMediaQuery('(min-width: 900px)')

  useEffect(() => {
    let cancelled = false
    setSides(null)
    setError(null)
    // Until publishing commits the patch, HEAD is the base side. Afterwards HEAD already
    // contains it and both sides are equal, so the base is rebuilt from the stored diff.
    Promise.all([
      getFileContent(runId, path, 'base').then((file) => file.content).catch(() => ''),
      getFileContent(runId, path, 'working').then((file) => file.content),
    ])
      .then(([base, working]) => {
        if (cancelled) return
        const original = base === working ? undoPatch(working, patch, path) : null
        setSides({ base: original ?? base, working })
      })
      .catch((reason: unknown) => {
        if (!cancelled) setError(reason instanceof Error ? reason.message : 'Could not load diff')
      })
    return () => {
      cancelled = true
    }
  }, [runId, path, patch])

  if (error) return <p className="empty">Could not load the diff: {error}</p>
  if (!sides) return <p className="empty">Loading diff…</p>

  return (
    <div className="diff">
      <ReactDiffViewer
        oldValue={sides.base}
        newValue={sides.working}
        splitView={wide}
        useDarkTheme
        hideSummary
        compareMethod={DiffMethod.WORDS}
        leftTitle={<span style={titleStyle}>Before</span>}
        rightTitle={<span style={titleStyle}>After the patch</span>}
        styles={diffStyles}
      />
    </div>
  )
}
