import { act, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import App from './App'
import * as client from './api/client'
import type { RunStatus, RunSummary } from './types'

function summary(status: RunStatus): RunSummary {
  return {
    id: 'run-1',
    repository_url: 'demo://vulnerable-python',
    owner_repo: null,
    model: null,
    status,
    phase: 'review',
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    total_findings: 4,
    scan_complete: true,
    validation_passed: true,
    pull_request_url: null,
  }
}

beforeEach(() => {
  vi.useFakeTimers()
  vi.stubGlobal('matchMedia', () => ({
    matches: false,
    addEventListener: vi.fn(),
    removeEventListener: vi.fn(),
  }))
  vi.spyOn(client, 'getHealth').mockRejectedValue(new Error('down'))
  vi.spyOn(client, 'getModels').mockResolvedValue([])
})

afterEach(() => {
  vi.useRealTimers()
  vi.unstubAllGlobals()
  vi.restoreAllMocks()
})

describe('the home page run list', () => {
  it('follows a run nobody has open, then stops asking', async () => {
    const listRuns = vi
      .spyOn(client, 'listRuns')
      .mockResolvedValueOnce([summary('running')])
      .mockResolvedValue([summary('awaiting_review')])
    render(<App />)
    await act(() => vi.advanceTimersByTimeAsync(0))
    expect(screen.getByText('Running')).toBeInTheDocument()

    await act(() => vi.advanceTimersByTimeAsync(3000))
    expect(screen.getByText('Needs your review')).toBeInTheDocument()

    await act(() => vi.advanceTimersByTimeAsync(30_000))
    expect(listRuns).toHaveBeenCalledTimes(2)
  })
})
