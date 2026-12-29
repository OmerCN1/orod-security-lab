import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import type { Finding } from '../../types'
import { FindingCard } from './FindingCard'

const FINDING: Finding = {
  id: 'f1',
  source: 'bandit',
  rule_id: 'B608',
  severity: 'medium',
  confidence: 'medium',
  title: 'Possible SQL injection',
  message: 'Possible SQL injection.',
  file_path: 'app.py',
  line: 3,
  evidence: null,
  remediation: null,
  cwe_ids: ['CWE-89'],
  advisory_ids: [],
  references: [],
  deterministic: true,
  dependency: null,
  fixed_versions: [],
}

describe('fix guides on a finding', () => {
  it('names the matching guide and links its source', () => {
    const guide = {
      id: 'bind-values',
      title: 'Bind SQL values',
      sources: ['https://docs.python.org/3/library/sqlite3.html'],
    }
    render(<FindingCard finding={{ ...FINDING, guides: [guide] }} />)

    const link = screen.getByRole('link', { name: 'Bind SQL values', hidden: true })
    expect(link).toHaveAttribute('href', guide.sources[0])
  })

  it('shows nothing for a run recorded before guides existed', () => {
    render(<FindingCard finding={FINDING} />)

    expect(screen.queryByText(/fix guide/i)).toBeNull()
  })
})
