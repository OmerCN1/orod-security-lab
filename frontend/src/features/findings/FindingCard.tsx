import type { Finding } from '../../types'
import { sourceLines } from './evidence'
import { SEVERITY } from './severity'

export function FindingCard({ finding }: { finding: Finding }) {
  const severity = SEVERITY[finding.severity]
  // Bandit's issue text is also the title, so a message identical to it adds nothing.
  const message =
    finding.message.replace(/\.$/, '').toLowerCase() === finding.title.toLowerCase()
      ? null
      : finding.message
  const longMessage = message !== null && message.length > 180
  const lines = sourceLines(finding)
  const retrieved = finding.rag_context ?? []
  const guides = finding.guides ?? []
  const hasMore =
    longMessage ||
    finding.remediation !== null ||
    finding.references.length > 0 ||
    guides.length > 0 ||
    retrieved.length > 0

  return (
    <article className="finding">
      <div className={`severity ${severity.tone}`}>
        {severity.label}
        <i aria-hidden>
          {[1, 2, 3, 4].map((step) => (
            <b key={step} data-on={step <= severity.level} />
          ))}
        </i>
      </div>

      <div className="min-w-0">
        <h3>{finding.title}</h3>
        {message && !longMessage && <p className="quiet mt-0.5">{message}</p>}

        <div className="finding-facts">
          {finding.file_path && (
            <span className="code" style={{ color: 'var(--ink)' }}>
              {finding.file_path}
              {finding.line ? `:${finding.line}` : ''}
            </span>
          )}
          {finding.dependency && finding.fixed_versions.length > 0 && (
            <span>
              {finding.dependency.name} {finding.dependency.version}, fixed in{' '}
              {finding.fixed_versions.join(', ')}
            </span>
          )}
          <span>
            {finding.source}
            {finding.rule_id !== finding.title && ` ${finding.rule_id}`}
          </span>
          {finding.cwe_ids.length > 0 && <span>{finding.cwe_ids.join(', ')}</span>}
        </div>

        {lines.length > 0 && (
          <pre className="source" tabIndex={0} aria-label="Flagged source">
            <code>
              {lines.map((line, index) => (
                <span key={index} className="source-line" data-flagged={line.flagged}>
                  <span>{line.number}</span>
                  {line.text}
                </span>
              ))}
            </code>
          </pre>
        )}

        {hasMore && (
          <details className="more">
            <summary>Details and references</summary>
            <dl>
              {longMessage && (
                <div>
                  <dt>What it means</dt>
                  <dd>{message}</dd>
                </div>
              )}
              {finding.remediation && (
                <div>
                  <dt>How to fix it</dt>
                  <dd>{finding.remediation}</dd>
                </div>
              )}
              {guides.length > 0 && (
                <div>
                  <dt>Matching fix guide</dt>
                  <dd>
                    <ul>
                      {guides.map((guide) => (
                        <li key={guide.id}>
                          <a className="link" href={guide.sources[0]} target="_blank" rel="noreferrer">
                            {guide.title}
                          </a>
                        </li>
                      ))}
                    </ul>
                  </dd>
                </div>
              )}
              {retrieved.length > 0 && (
                <div>
                  <dt>Related advisories from the local store</dt>
                  <dd>
                    Retrieved by similarity as context only. They did not decide this finding.
                    <ul className="mt-1.5 list-disc pl-5">
                      {retrieved.map((text) => (
                        <li key={text}>{text.split('\n').slice(0, 2).join(': ').slice(0, 160)}</li>
                      ))}
                    </ul>
                  </dd>
                </div>
              )}
              {finding.references.length > 0 && (
                <div>
                  <dt>References</dt>
                  <dd>
                    <ul>
                      {finding.references.slice(0, 5).map((url) => (
                        <li key={url}>
                          <a className="link" href={url} target="_blank" rel="noreferrer">
                            {url.replace(/^https?:\/\//, '')}
                          </a>
                        </li>
                      ))}
                    </ul>
                  </dd>
                </div>
              )}
            </dl>
          </details>
        )}
      </div>
    </article>
  )
}
