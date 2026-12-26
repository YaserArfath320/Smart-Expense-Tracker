import { AlertCircle, CheckCircle2, Info, X } from 'lucide-react'
import type { ToastItem } from '../types'

const TONE_MAP = {
  success: { icon: CheckCircle2, color: 'var(--success)', bg: 'var(--success-soft)' },
  error: { icon: AlertCircle, color: 'var(--danger)', bg: 'var(--danger-soft)' },
  info: { icon: Info, color: 'var(--primary)', bg: 'var(--primary-soft)' },
}

export function ToastStack({
  toasts,
  onDismiss,
}: {
  toasts: ToastItem[]
  onDismiss: (id: number) => void
}) {
  if (!toasts.length) return null
  return (
    <div className="fixed bottom-20 right-4 z-[60] flex flex-col gap-2 lg:bottom-6 lg:right-6">
      {toasts.map((t) => {
        const meta = TONE_MAP[t.tone]
        const Icon = meta.icon
        return (
          <div
            key={t.id}
            className="animate-toast flex min-w-[260px] max-w-[360px] items-center gap-3 rounded-xl border px-3.5 py-3 shadow-xl"
            style={{
              background: 'var(--surface)',
              borderColor: 'var(--border)',
              boxShadow: 'var(--shadow-modal)',
            }}
          >
            <span
              className="flex h-7 w-7 shrink-0 items-center justify-center rounded-lg"
              style={{ background: meta.bg, color: meta.color }}
            >
              <Icon className="h-4 w-4" />
            </span>
            <span className="flex-1 text-[13px] font-medium" style={{ color: 'var(--text)' }}>
              {t.message}
            </span>
            <button
              onClick={() => onDismiss(t.id)}
              className="cursor-pointer rounded-md p-1 opacity-60 hover:opacity-100"
              style={{ color: 'var(--text-secondary)' }}
              aria-label="Dismiss notification"
            >
              <X className="h-3.5 w-3.5" />
            </button>
          </div>
        )
      })}
    </div>
  )
}
