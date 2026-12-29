import { useState } from 'react'
import { Check, Lock, RotateCw } from 'lucide-react'
import type { ReviewDecision, ReviewRequest } from '../../types'

/**
 * The decision the run is blocked on. It docks to the bottom of the viewport rather than
 * sitting in a pane header, because it is the one thing the run needs from a person.
 *
 * Approve is disabled when validation failed *and says why* — the backend refuses such a
 * submission in two places, so a silently greyed button would misrepresent a hard rule as
 * a UI preference.
 */
export function DecisionBar({
  review,
  busy,
  onDecide,
}: {
  review: ReviewRequest
  busy: boolean
  onDecide: (decision: ReviewDecision, feedback?: string) => void
}) {
  const [feedbackOpen, setFeedbackOpen] = useState(false)
  const [feedback, setFeedback] = useState('')
  const canSend = feedback.trim().length > 0

  if (review.can_retry) {
    return (
      <section className="decision" aria-label="Your decision">
        <div className="decision-row">
          <div className="min-w-0 flex-1 basis-[320px]">
            <p className="sign text-[20px]">No model could write a patch</p>
            <p className="decision-summary quiet mt-1 max-w-[80ch] text-[15px] leading-[1.45]">
              {review.validation_summary}
            </p>
            <p className="mt-1 text-[15px] leading-[1.45]">
              The findings are kept. Trying again asks the model without a new scan.
            </p>
          </div>
          <div className="flex flex-wrap gap-2.5">
            <button
              type="button"
              className="button button-solid"
              disabled={busy}
              onClick={() => onDecide('retry')}
            >
              <RotateCw size={15} /> Try again
            </button>
            <button type="button" className="button" disabled={busy} onClick={() => onDecide('reject')}>
              Close the run
            </button>
          </div>
        </div>
      </section>
    )
  }

  return (
    <section className="decision" aria-label="Your decision">
      <div className="decision-row">
        <div className="min-w-0 flex-1 basis-[320px]">
          <p className="sign text-[20px]">
            {review.can_approve ? 'The patch passed. Open a draft pull request?' : 'The patch is blocked'}
          </p>
          <p className="decision-summary quiet mt-1 max-w-[80ch] text-[15px] leading-[1.45]">
            {review.validation_summary || review.explanation || 'Waiting for your decision.'}
            {review.revision_count > 0 &&
              ` You have sent this patch back ${review.revision_count === 1 ? 'once' : `${review.revision_count} times`}.`}
          </p>
          {!review.can_approve && (
            <p className="mt-1 text-[15px] leading-[1.45]">
              Approve stays locked until validation passes. A failing patch can never open a pull
              request.
            </p>
          )}
        </div>

        <div className="flex flex-wrap gap-2.5">
          <button
            type="button"
            className="button approve"
            disabled={busy || !review.can_approve}
            onClick={() => onDecide('approve')}
          >
            {review.can_approve ? <Check size={17} strokeWidth={2.6} /> : <Lock size={15} />}
            Approve and open draft PR
          </button>
          <button
            type="button"
            className="button"
            disabled={busy}
            aria-expanded={feedbackOpen}
            onClick={() => setFeedbackOpen((open) => !open)}
          >
            Send it back
          </button>
          <button
            type="button"
            className="button"
            disabled={busy}
            onClick={() => onDecide('reject')}
          >
            Reject
          </button>
        </div>
      </div>

      {feedbackOpen && (
        <div className="mt-4 max-w-[760px]">
          <label className="field-label" htmlFor="review-feedback">
            What should the Developer do differently?
          </label>
          <textarea
            id="review-feedback"
            className="field min-h-20 resize-y"
            autoFocus
            value={feedback}
            onChange={(event) => setFeedback(event.target.value)}
            placeholder="Remove shell=True. That is the high-severity finding, not the executable path."
          />
          <div className="mt-2.5 flex flex-wrap justify-end gap-2.5">
            <button type="button" className="button" onClick={() => setFeedbackOpen(false)}>
              Cancel
            </button>
            <button
              type="button"
              className="button button-solid"
              disabled={busy || !canSend}
              onClick={() => onDecide('regenerate', feedback.trim())}
            >
              Send &amp; regenerate
            </button>
          </div>
        </div>
      )}
    </section>
  )
}
