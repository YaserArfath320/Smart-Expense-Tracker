import { useEffect, useRef, useState } from 'react'
import { Bell, Menu, Moon, Search, Sun } from 'lucide-react'
import type { AlertItem } from '../types'
import { getGreeting, getInitials } from '../lib/format'

interface HeaderProps {
  title?: string
  subtitle?: string
  userName: string
  darkMode: boolean
  onToggleDarkMode: (e?: React.MouseEvent<HTMLButtonElement>) => void
  onOpenMobileMenu: () => void
  alerts: AlertItem[]
  searchValue?: string
  onSearchChange?: (val: string) => void
  showSearch?: boolean
  onOpenProfile?: () => void
}

const ALERT_COLORS: Record<AlertItem['level'], string> = {
  danger: 'var(--danger)',
  warning: 'var(--warning)',
  success: 'var(--success)',
  info: 'var(--primary)',
}

export function Header({
  title,
  subtitle,
  userName,
  darkMode,
  onToggleDarkMode,
  onOpenMobileMenu,
  alerts,
  searchValue = '',
  onSearchChange,
  showSearch = true,
  onOpenProfile,
}: HeaderProps) {
  const [notifOpen, setNotifOpen] = useState(false)
  const bellRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const handleClick = (e: MouseEvent) => {
      if (bellRef.current && !bellRef.current.contains(e.target as Node)) {
        setNotifOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClick)
    return () => document.removeEventListener('mousedown', handleClick)
  }, [])

  const today = new Date().toLocaleDateString('en-US', {
    weekday: 'long',
    month: 'long',
    day: 'numeric',
    year: 'numeric',
  })

  const hasUrgent = alerts.some((a) => a.level === 'danger' || a.level === 'warning')

  return (
    <header className="mb-6 flex flex-wrap items-center justify-between gap-4">
      <div className="flex items-center gap-3 min-w-0">
        <button
          onClick={onOpenMobileMenu}
          className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl border lg:hidden"
          style={{
            background: 'var(--surface)',
            borderColor: 'var(--border)',
            color: 'var(--text)',
          }}
          aria-label="Open menu"
        >
          <Menu className="h-4 w-4" />
        </button>
        <div className="min-w-0">
          <h1
            className="truncate text-[22px] sm:text-[26px] font-bold tracking-[-0.03em] leading-tight"
            style={{ color: 'var(--text)' }}
          >
            {title ?? getGreeting(userName)}
          </h1>
          <p className="truncate text-[13px] mt-0.5" style={{ color: 'var(--text-secondary)' }}>
            {subtitle ?? today}
          </p>
        </div>
      </div>

      <div className="flex items-center gap-2.5 w-full sm:w-auto">
        {showSearch && onSearchChange && (
          <div className="relative flex-1 sm:w-64 sm:flex-none">
            <Search
              className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2"
              style={{ color: 'var(--text-muted)' }}
            />
            <input
              type="text"
              value={searchValue}
              onChange={(e) => onSearchChange(e.target.value)}
              placeholder="Search transactions…"
              className="fx-input pl-9 h-9.5 text-[13px]"
            />
          </div>
        )}

        {/* Smooth Animated Dark Mode Toggle */}
        <button
          onClick={onToggleDarkMode}
          className="btn-secondary flex h-9.5 w-9.5 shrink-0 cursor-pointer items-center justify-center rounded-xl"
          title={darkMode ? 'Switch to light mode' : 'Switch to dark mode'}
          aria-label={darkMode ? 'Switch to light mode' : 'Switch to dark mode'}
        >
          <span className="theme-icon-wrap">
            <Sun
              className="theme-icon h-[17px] w-[17px]"
              style={{
                opacity: darkMode ? 1 : 0,
                transform: darkMode ? 'rotate(0deg) scale(1)' : 'rotate(-90deg) scale(0.5)',
              }}
            />
            <Moon
              className="theme-icon h-[17px] w-[17px]"
              style={{
                opacity: darkMode ? 0 : 1,
                transform: darkMode ? 'rotate(90deg) scale(0.5)' : 'rotate(0deg) scale(1)',
              }}
            />
          </span>
        </button>

        {/* Notifications */}
        <div ref={bellRef} className="relative shrink-0">
          <button
            onClick={() => setNotifOpen((o) => !o)}
            className="btn-secondary relative flex h-9.5 w-9.5 cursor-pointer items-center justify-center rounded-xl"
            title="Notifications"
            aria-label="Notifications"
          >
            <Bell className="h-[17px] w-[17px]" />
            {hasUrgent && (
              <span
                className="absolute right-2 top-2 h-2 w-2 rounded-full ring-2"
                style={{
                  background: 'var(--danger)',
                  boxShadow: '0 0 0 2px var(--surface)',
                }}
              />
            )}
          </button>

          {notifOpen && (
            <div
              className="animate-page absolute right-0 top-12 z-40 w-80 rounded-2xl border p-3 shadow-xl"
              style={{
                background: 'var(--surface)',
                borderColor: 'var(--border)',
                boxShadow: 'var(--shadow-modal)',
              }}
            >
              <div className="flex items-center justify-between px-1 pb-2.5">
                <span className="text-[13px] font-semibold" style={{ color: 'var(--text)' }}>
                  Notifications
                </span>
                <span
                  className="rounded-full px-2 py-0.5 text-[11px] font-semibold"
                  style={{ background: 'var(--surface-subtle)', color: 'var(--text-secondary)' }}
                >
                  {alerts.length}
                </span>
              </div>
              <div className="space-y-1.5">
                {alerts.map((alert, i) => (
                  <div
                    key={i}
                    className="flex items-start gap-2.5 rounded-xl border p-2.5 text-[12.5px] leading-snug"
                    style={{
                      background: 'var(--surface-subtle)',
                      borderColor: 'var(--border)',
                      color: 'var(--text)',
                    }}
                  >
                    <span
                      className="mt-1.5 h-2 w-2 shrink-0 rounded-full"
                      style={{ background: ALERT_COLORS[alert.level] }}
                    />
                    <span>{alert.text}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* User Avatar */}
        <button
          onClick={onOpenProfile}
          className="btn-secondary hidden sm:flex h-9.5 shrink-0 cursor-pointer items-center gap-2 rounded-full pl-1 pr-3"
          title="Account & Settings"
        >
          <span
            className="flex h-7 w-7 items-center justify-center rounded-full text-[11px] font-bold text-white"
            style={{ background: 'linear-gradient(135deg, #635BFF 0%, #8B5CF6 100%)' }}
          >
            {getInitials(userName)}
          </span>
          <span className="max-w-[96px] truncate text-[13px] font-semibold" style={{ color: 'var(--text)' }}>
            {userName || 'User'}
          </span>
        </button>
      </div>
    </header>
  )
}
