import { useId, useState } from 'react'
import type { ModelOption } from '../../types'

/**
 * Target, model and consent for one scan. Consent to run a repository's tests belongs to
 * the exact target it was given for: editing the target or submitting clears it.
 */
export function ScanForm({
  models,
  busy,
  onStart,
  onCancel,
}: {
  models: ModelOption[]
  busy: boolean
  onStart: (target: string, model: string | null, trusted: boolean) => void
  onCancel?: () => void
}) {
  const id = useId()
  const [target, setTarget] = useState('demo://vulnerable-python')
  const [model, setModel] = useState<string | null>(null)
  const [trusted, setTrusted] = useState(false)

  const selected = models.find((option) => option.id === model)
  const fallback = models.find((option) => option.is_default)

  return (
    <form
      onSubmit={(event) => {
        event.preventDefault()
        if (target.trim()) {
          onStart(target.trim(), model, trusted)
          setTrusted(false)
        }
      }}
    >
      <div className="flex flex-col gap-5">
        <div>
          <label className="field-label" htmlFor={`${id}-target`}>
            Target repository
          </label>
          <input
            id={`${id}-target`}
            className="field"
            value={target}
            spellCheck={false}
            autoCapitalize="off"
            onChange={(event) => {
              setTarget(event.target.value)
              setTrusted(false)
            }}
            placeholder="https://github.com/owner/repo"
          />
          <p className="field-help">
            A GitHub repository you can push to, or the built-in{' '}
            <span className="code">demo://vulnerable-python</span>.
          </p>
        </div>

        <div>
          <label className="field-label" htmlFor={`${id}-model`}>
            Model
          </label>
          <select
            id={`${id}-model`}
            className="field"
            disabled={models.length === 0}
            value={model ?? ''}
            onChange={(event) => setModel(event.target.value || null)}
          >
            <option value="">{fallback ? `Default (${fallback.id})` : 'Default'}</option>
            {models.map((option) => (
              <option key={option.id} value={option.id} disabled={!option.available}>
                {option.id}
                {option.available ? '' : ' (not available)'}
              </option>
            ))}
          </select>
          {selected && <p className="field-help">{selected.detail}</p>}
          {!selected && fallback && !fallback.available && (
            <p className="field-help" style={{ color: 'var(--hold)' }}>
              {fallback.id} is not available: {fallback.detail}. A scan still
              reports findings, but only a fallback model could write a patch.
            </p>
          )}
        </div>

        <label className="flex items-start gap-3">
          <input
            type="checkbox"
            checked={trusted}
            onChange={(event) => setTrusted(event.target.checked)}
            className="mt-0.5 shrink-0"
          />
          <span className="text-[15px] leading-[1.45]">
            <b className="font-semibold">I trust this repository and allow its tests to run.</b>
            <span className="quiet mt-0.5 block">
              GitHub repositories are tested in an isolated, offline container; demo tests run on
              this machine. Without this, OROD can scan but cannot validate or publish a fix.
            </span>
          </span>
        </label>
      </div>

      <div className="mt-6 flex justify-end gap-2.5">
        {onCancel && (
          <button
            type="button"
            className="button"
            onClick={() => {
              setTrusted(false)
              onCancel()
            }}
          >
            Cancel
          </button>
        )}
        <button
          type="submit"
          className={`button button-solid ${onCancel ? '' : 'w-full'}`}
          disabled={busy || !target.trim()}
        >
          {busy ? 'Starting…' : 'Start scan'}
        </button>
      </div>
    </form>
  )
}
