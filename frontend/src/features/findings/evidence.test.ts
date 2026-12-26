import { describe, expect, it } from 'vitest'
import { sourceLines } from './evidence'

describe('evidence lines', () => {
  it('reads the numbers bandit writes and flags the reported line', () => {
    expect(sourceLines({ evidence: '4 def f(x):\n5     return eval(x)\n', line: 5 })).toEqual([
      { number: 4, text: 'def f(x):', flagged: false },
      { number: 5, text: '    return eval(x)', flagged: true },
    ])
  })

  it('numbers a bare line from the finding itself', () => {
    expect(sourceLines({ evidence: 'subprocess.run(', line: 9 })).toEqual([
      { number: 9, text: 'subprocess.run(', flagged: true },
    ])
  })

  it('does not mistake source that starts with a digit for a line number', () => {
    expect(sourceLines({ evidence: '1 + user_input', line: 30 })).toEqual([
      { number: 30, text: '1 + user_input', flagged: true },
    ])
  })

  it('shows nothing when a finding has no evidence', () => {
    expect(sourceLines({ evidence: null, line: null })).toEqual([])
  })
})
