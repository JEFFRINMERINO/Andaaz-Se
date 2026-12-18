import { useEffect, useRef } from 'react'
import { X } from 'lucide-react'

export default function Dialog({ close, children, label, dismissBackdrop = true }) {
  const ref = useRef()
  useEffect(() => {
    const dialog = ref.current
    dialog.showModal()
    return () => dialog.close()
  }, [])
  return (
    <dialog aria-label={label} ref={ref} onCancel={close}
      onClick={e => { if (dismissBackdrop && e.target === ref.current) close() }}>
      <div className="dialog-body">
        <button aria-label="Close" className="circle close" onClick={close}><X /></button>
        {children}
      </div>
    </dialog>
  )
}
