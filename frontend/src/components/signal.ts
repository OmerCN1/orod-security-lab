import type { RunStatus } from '../types'

/** The four lamp colours, plus an unlit one. Every coloured element maps to one of these. */
export type Signal = 'go' | 'hold' | 'stop' | 'move' | 'idle'

export const RUN_SIGNAL: Record<RunStatus, Signal> = {
  queued: 'idle',
  running: 'move',
  awaiting_review: 'hold',
  completed: 'go',
  failed: 'stop',
  cancelled: 'idle',
}
