import type { Finding } from '../../types'

export interface SourceLine {
  number: number | null
  text: string
  flagged: boolean
}

/**
 * Splits a finding's evidence into numbered lines.
 *
 * Bandit prefixes every line with its number; the other scanners send the bare line. Only
 * an unbroken run of increasing numbers is treated as numbering, so source that merely
 * starts with a digit is left alone.
 */
export function sourceLines({ evidence, line }: Pick<Finding, 'evidence' | 'line'>): SourceLine[] {
  const rows = (evidence ?? '').replace(/\s+$/, '').split('\n')
  if (rows.length === 1 && rows[0].trim() === '') return []

  const matches = rows.map((row) => /^(\d+) ?(.*)$/.exec(row))
  const first = matches[0] ? Number(matches[0][1]) : null
  const numbered =
    first !== null &&
    matches.every((match, index) => match !== null && Number(match[1]) === first + index) &&
    (line === null || (line >= first && line < first + rows.length))
  if (numbered) {
    return matches.map((match) => {
      const number = Number(match![1])
      return { number, text: match![2], flagged: number === line }
    })
  }
  return rows.map((text, index) => ({
    number: line === null ? null : line + index,
    text,
    flagged: line !== null && index === 0,
  }))
}
