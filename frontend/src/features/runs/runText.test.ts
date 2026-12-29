import { describe, expect, it } from 'vitest'
import type { RunRecord } from '../../types'
import { runSentence } from './runText'

const run = (partial: Partial<RunRecord>) =>
  ({ findings: [{}], scan_complete: true, patch: null, model_error: 'qwen: down', ...partial }) as RunRecord

describe('runSentence without a model', () => {
  it('does not blame a patch while the run waits for a retry', () => {
    const review = { can_approve: false, can_retry: true } as RunRecord['review']
    expect(runSentence(run({ status: 'awaiting_review', review }), null)).toBe(
      'No model answered, so there is no patch yet. The findings are kept.',
    )
  })

  it('gives the reason a finished run has no patch', () => {
    expect(runSentence(run({ status: 'completed' }), null)).toBe(
      'No model answered, so the run finished without a patch.',
    )
  })
})
