/** The part of a unified diff that changes one file, or `null` when it does not. */
function sectionFor(diff: string, path: string): string[] | null {
  const lines = diff.split('\n')
  const start = lines.findIndex((line) => line.startsWith('diff --git ') && line.endsWith(` b/${path}`))
  if (start < 0) return null
  const length = lines.slice(start + 1).findIndex((line) => line.startsWith('diff --git '))
  return lines.slice(start, length < 0 ? undefined : start + 1 + length)
}

/**
 * Undoes one file's part of a patch: given the patched content, returns the original.
 *
 * Publishing commits the patch, after which the repository's own HEAD is the patched file
 * and the base side read from it shows no change. The stored diff still knows what was
 * there. Returns `null` when the diff does not match the content exactly, because a
 * guessed "before" would misreport what changed.
 */
export function undoPatch(patched: string, diff: string, path: string): string | null {
  const section = sectionFor(diff, path)
  if (!section) return null

  const source = patched.split('\n')
  const result: string[] = []
  let cursor = 0
  let hunks = 0
  let inHunk = false

  for (const line of section) {
    const header = /^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@/.exec(line)
    if (header) {
      // A zero-length side names the line before the change, not the first line of it.
      const start = header[2] === '0' ? Number(header[1]) : Number(header[1]) - 1
      if (start < cursor || start > source.length) return null
      result.push(...source.slice(cursor, start))
      cursor = start
      hunks += 1
      inHunk = true
      continue
    }
    if (!inHunk) continue
    const text = line.slice(1)
    if (line.startsWith('-')) {
      result.push(text)
    } else if (line.startsWith('+') || line.startsWith(' ')) {
      if (source[cursor] !== text) return null
      if (line.startsWith(' ')) result.push(text)
      cursor += 1
    }
  }
  if (hunks === 0) return null
  return [...result, ...source.slice(cursor)].join('\n')
}
