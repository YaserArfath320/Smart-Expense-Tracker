import { useRef, useState } from 'react'
import { Download, Moon, Save, Sun, Upload } from 'lucide-react'
import type { AlertItem, AppSettings, PageId } from '../types'
import { api } from '../api'
import { Header } from '../components/Header'

interface SettingsProps {
  settings: AppSettings
  txCount: number
  darkMode: boolean
  alerts: AlertItem[]
  onToggleDarkMode: (e?: React.MouseEvent<HTMLButtonElement>) => void
  onOpenMobileMenu: () => void
  onNavigate: (page: PageId) => void
  onSaveSettings: (patch: Partial<AppSettings>, message?: string) => Promise<void>
  onImportCsv: (file: File, mode: 'append' | 'replace') => Promise<void>
}

const CURRENCIES = [
  { label: 'INR (₹)', value: '₹' },
  { label: 'USD ($)', value: '$' },
  { label: 'EUR (€)', value: '€' },
  { label: 'GBP (£)', value: '£' },
]

export function Settings({
  settings,
  txCount,
  darkMode,
  alerts,
  onToggleDarkMode,
  onOpenMobileMenu,
  onNavigate,
  onSaveSettings,
  onImportCsv,
}: SettingsProps) {
  const [userName, setUserName] = useState(settings.user_name || 'Yaser')
  const [currency, setCurrency] = useState(settings.currency || '₹')
  const [importMode, setImportMode] = useState<'append' | 'replace'>('append')
  const [uploading, setUploading] = useState(false)
  const fileRef = useRef<HTMLInputElement>(null)

  const handleSavePrefs = async (e: React.FormEvent) => {
    e.preventDefault()
    await onSaveSettings(
      { user_name: userName.trim() || 'Yaser', currency },
      'Preferences saved.',
    )
  }

  const handleFileChange = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return
    setUploading(true)
    try {
      await onImportCsv(file, importMode)
    } finally {
      setUploading(false)
      if (fileRef.current) fileRef.current.value = ''
    }
  }

  return (
    <div className="animate-page space-y-5">
      <Header
        title="Settings"
        subtitle="Manage your profile, appearance, and CSV data backup"
        userName={settings.user_name}
        darkMode={darkMode}
        onToggleDarkMode={onToggleDarkMode}
        onOpenMobileMenu={onOpenMobileMenu}
        alerts={alerts}
        showSearch={false}
        onOpenProfile={() => onNavigate('settings')}
      />

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
        {/* Profile */}
        <form onSubmit={handleSavePrefs} className="surface-card space-y-4 p-6">
          <div>
            <h2 className="text-[15px] font-semibold" style={{ color: 'var(--text)' }}>
              Profile & Preferences
            </h2>
            <p className="mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
              Personalize your workspace display name and currency
            </p>
          </div>

          <div>
            <label className="mb-1.5 block text-[12px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
              Display Name
            </label>
            <input
              type="text"
              value={userName}
              onChange={(e) => setUserName(e.target.value)}
              className="fx-input"
            />
          </div>

          <div>
            <label className="mb-1.5 block text-[12px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
              Currency
            </label>
            <select
              value={currency}
              onChange={(e) => setCurrency(e.target.value)}
              className="fx-input cursor-pointer"
            >
              {CURRENCIES.map((c) => (
                <option key={c.value} value={c.value}>
                  {c.label}
                </option>
              ))}
            </select>
          </div>

          <button
            type="submit"
            className="btn-primary flex cursor-pointer items-center gap-2 rounded-xl px-4 py-2.5 text-[13px] font-semibold"
          >
            <Save className="h-4 w-4" />
            Save Preferences
          </button>
        </form>

        {/* Appearance */}
        <div className="surface-card flex flex-col justify-between p-6">
          <div>
            <h2 className="text-[15px] font-semibold" style={{ color: 'var(--text)' }}>
              Appearance
            </h2>
            <p className="mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
              Switch effortlessly between crisp light and deep charcoal dark modes
            </p>

            <div className="mt-5 grid grid-cols-2 gap-3">
              <button
                onClick={(e) => darkMode && onToggleDarkMode(e)}
                className="flex cursor-pointer items-center gap-2.5 rounded-xl border p-3.5 text-left transition-all"
                style={{
                  background: !darkMode ? 'var(--primary-soft)' : 'var(--surface-subtle)',
                  borderColor: !darkMode ? 'var(--primary-border)' : 'var(--border)',
                  color: !darkMode ? 'var(--primary)' : 'var(--text-secondary)',
                }}
              >
                <Sun className="h-4 w-4" />
                <span className="text-[13px] font-semibold">Light</span>
              </button>
              <button
                onClick={(e) => !darkMode && onToggleDarkMode(e)}
                className="flex cursor-pointer items-center gap-2.5 rounded-xl border p-3.5 text-left transition-all"
                style={{
                  background: darkMode ? 'var(--primary-soft)' : 'var(--surface-subtle)',
                  borderColor: darkMode ? 'var(--primary-border)' : 'var(--border)',
                  color: darkMode ? 'var(--primary)' : 'var(--text-secondary)',
                }}
              >
                <Moon className="h-4 w-4" />
                <span className="text-[13px] font-semibold">Dark</span>
              </button>
            </div>
          </div>

          <p className="mt-5 text-[12px]" style={{ color: 'var(--text-muted)' }}>
            Stored records: <strong style={{ color: 'var(--text)' }}>{txCount}</strong> in{' '}
            <code>expenses.csv</code>
          </p>
        </div>
      </div>

      {/* Import / Export CSV */}
      <div className="surface-card space-y-5 p-6">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <h2 className="text-[15px] font-semibold" style={{ color: 'var(--text)' }}>
              Import & Export Data
            </h2>
            <p className="mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
              Download a full backup or import records from a CSV file
            </p>
          </div>
          <a
            href={api.exportUrl}
            download="expenses.csv"
            className="btn-secondary flex items-center gap-2 rounded-xl px-4 py-2.5 text-[13px] font-semibold"
          >
            <Download className="h-4 w-4" />
            Download CSV
          </a>
        </div>

        <div className="border-t pt-5" style={{ borderColor: 'var(--border)' }}>
          <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
            <p className="text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
              Required columns: <code>Date</code>, <code>Amount</code>, <code>Category</code>, <code>Description</code>
            </p>
            <div className="flex rounded-xl p-1" style={{ background: 'var(--surface-subtle)' }}>
              {(['append', 'replace'] as const).map((m) => {
                const active = importMode === m
                return (
                  <button
                    key={m}
                    onClick={() => setImportMode(m)}
                    className="cursor-pointer rounded-lg px-3 py-1 text-[12px] font-semibold capitalize transition-all"
                    style={{
                      background: active ? 'var(--surface)' : 'transparent',
                      color: active ? 'var(--primary)' : 'var(--text-secondary)',
                      boxShadow: active ? 'var(--shadow-card)' : 'none',
                    }}
                  >
                    {m}
                  </button>
                )
              })}
            </div>
          </div>

          <input
            ref={fileRef}
            type="file"
            accept=".csv,text/csv"
            onChange={handleFileChange}
            className="hidden"
          />
          <button
            onClick={() => fileRef.current?.click()}
            disabled={uploading}
            className="flex w-full cursor-pointer flex-col items-center justify-center rounded-2xl border border-dashed px-6 py-8 text-center transition-colors disabled:opacity-60"
            style={{
              borderColor: 'var(--border-strong)',
              background: 'var(--surface-subtle)',
              color: 'var(--text-secondary)',
            }}
            onMouseEnter={(e) => (e.currentTarget.style.borderColor = 'var(--primary)')}
            onMouseLeave={(e) => (e.currentTarget.style.borderColor = 'var(--border-strong)')}
          >
            <Upload className="mb-2 h-6 w-6" style={{ color: 'var(--primary)' }} />
            <span className="text-[13.5px] font-semibold" style={{ color: 'var(--text)' }}>
              {uploading ? 'Importing CSV…' : 'Click to upload a CSV file'}
            </span>
            <span className="mt-1 text-[12px]">
              Mode: <strong className="capitalize">{importMode}</strong> existing records
            </span>
          </button>
        </div>
      </div>
    </div>
  )
}
