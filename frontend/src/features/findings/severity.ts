import type { Finding } from '../../types'

export const SEVERITY: Record<Finding['severity'], { label: string; tone: string; level: number }> = {
  critical: { label: 'Critical', tone: 'tone-stop', level: 4 },
  high: { label: 'High', tone: 'tone-stop', level: 3 },
  medium: { label: 'Medium', tone: 'tone-hold', level: 2 },
  low: { label: 'Low', tone: 'tone-idle', level: 1 },
  info: { label: 'Info', tone: 'tone-idle', level: 0 },
}
