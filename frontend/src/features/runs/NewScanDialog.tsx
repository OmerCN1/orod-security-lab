import { useEffect, useRef, useState } from 'react'
import { X } from 'lucide-react'
import type { ModelOption } from '../../types'
import { ScanForm } from './ScanForm'

/**
 * The scan form over an open run. A native `<dialog>`: focus trapping, Escape and the
 * backdrop come from the platform instead of from hand-written key handlers.
 */
export function NewScanDialog({
  open,
  models,
  busy,
  onStart,
  onClose,
}: {
  open: boolean
  models: ModelOption[]
  busy: boolean
  onStart: (target: string, model: string | null, trusted: boolean) => void
  onClose: () => void
}) {
  const ref = useRef<HTMLDialogElement | null>(null)
  // Remounts the form on every close, however it was closed, so consent never carries over.
  const [session, setSession] = useState(0)

  const close = () => {
    setSession((current) => current + 1)
    onClose()
  }

  useEffect(() => {
    const dialog = ref.current
    if (!dialog) return
    if (open && !dialog.open) dialog.showModal()
    if (!open && dialog.open) dialog.close()
  }, [open])

  return (
    <dialog
      ref={ref}
      className="dialog"
      aria-labelledby="new-scan-title"
      onClose={close}
      onClick={(event) => {
        // A click landing on the dialog element itself is a click on the backdrop.
        if (event.target === ref.current) close()
      }}
    >
      <div className="p-6">
        <div className="mb-5 flex items-center justify-between">
          <h2 id="new-scan-title" className="sign text-[26px]">
            New scan
          </h2>
          <button type="button" className="icon-button -mr-2" onClick={close} aria-label="Close">
            <X size={20} />
          </button>
        </div>
        <ScanForm key={session} models={models} busy={busy} onStart={onStart} onCancel={close} />
      </div>
    </dialog>
  )
}
