import type { RunRecord, RunSummary } from '../../types'

export function repositoryName(url: string): string {
  return url.replace(/^https:\/\/github\.com\//, '').replace(/^demo:\/\//, '').replace(/\.git$/, '')
}

/** Same-day runs show a clock; older ones a date. Both are quicker to scan than a full stamp. */
export function when(iso: string): string {
  const date = new Date(iso)
  return date.toDateString() === new Date().toDateString()
    ? date.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' })
    : date.toLocaleDateString('en-GB', { month: 'short', day: 'numeric' })
}

/** The one thing worth knowing about a past run, most important first. */
export function summaryLine(summary: RunSummary): string {
  if (summary.status === 'queued') return 'Queued'
  if (summary.status === 'running') return 'Running'
  if (summary.status === 'awaiting_review') return 'Needs your review'
  if (summary.status === 'failed') return 'Failed'
  if (summary.status === 'cancelled') return 'Cancelled'
  if (summary.scan_complete === false) return 'Scan incomplete'
  if (summary.pull_request_url) return 'Draft PR opened'
  if (summary.total_findings === 0) return 'No findings'
  return `${summary.total_findings} finding${summary.total_findings === 1 ? '' : 's'}`
}

/** Where the run stands, as a sentence under its name. */
export function runSentence(run: RunRecord, workingAgent: string | null): string {
  switch (run.status) {
    case 'queued':
      return 'Waiting for a free slot.'
    case 'running':
      return workingAgent ? `${workingAgent} is working.` : 'The run is in progress.'
    case 'awaiting_review':
      if (run.review?.can_retry) return 'No model answered, so there is no patch yet. The findings are kept.'
      return run.review?.can_approve
        ? 'The patch passed validation and waits for your approval.'
        : 'The patch did not pass validation. Decide what happens next.'
    case 'failed':
      return run.error ?? 'The run failed.'
    case 'cancelled':
      return 'You stopped this run.'
    case 'completed':
      if (run.pull_request) return 'The fix is on GitHub as a draft pull request.'
      if (run.scan_complete === false) return 'The scan was incomplete, so this is not a clean result.'
      if (run.findings.length === 0) return 'No security problems found.'
      if (!run.patch && run.model_error) return 'No model answered, so the run finished without a patch.'
      if (!run.patch) return 'The run finished without a patch.'
      if (run.validation && !run.validation.passed) return 'The run finished, but the patch did not pass validation.'
      if (run.metrics?.review_decision === 'reject') return 'You rejected the patch.'
      return 'The patch passed validation. No pull request was opened.'
  }
}
