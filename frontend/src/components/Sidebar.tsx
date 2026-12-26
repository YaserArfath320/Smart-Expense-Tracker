import {
  BarChart3,
  ChevronLeft,
  ChevronRight,
  FolderKanban,
  LayoutDashboard,
  Plus,
  ReceiptText,
  Settings,
  Wallet,
  X,
} from 'lucide-react'
import type { PageId } from '../types'
import { getInitials } from '../lib/format'

interface SidebarProps {
  activePage: PageId
  onNavigate: (page: PageId) => void
  onNewTransaction: () => void
  collapsed: boolean
  onToggleCollapse: () => void
  mobileOpen: boolean
  onCloseMobile: () => void
  userName: string
  txCount: number
}

const NAV_ITEMS: { id: PageId; label: string; icon: typeof LayoutDashboard }[] = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'transactions', label: 'Transactions', icon: ReceiptText },
  { id: 'analytics', label: 'Analytics', icon: BarChart3 },
  { id: 'budgets', label: 'Budgets', icon: Wallet },
  { id: 'categories', label: 'Categories', icon: FolderKanban },
  { id: 'settings', label: 'Settings', icon: Settings },
]

export function Sidebar({
  activePage,
  onNavigate,
  onNewTransaction,
  collapsed,
  onToggleCollapse,
  mobileOpen,
  onCloseMobile,
  userName,
  txCount,
}: SidebarProps) {
  const initials = getInitials(userName)

  const handleNav = (id: PageId) => {
    onNavigate(id)
    onCloseMobile()
  }

  const sidebarBody = (isMobile = false) => (
    <div className="flex h-full flex-col">
      {/* Brand */}
      <div
        className={`flex items-center ${
          collapsed && !isMobile ? 'justify-center px-2' : 'justify-between px-4'
        } pt-5 pb-4`}
      >
        <div className="flex items-center gap-3 min-w-0">
          <div
            className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl text-white shadow-sm"
            style={{
              background: 'linear-gradient(135deg, #635BFF 0%, #8B5CF6 100%)',
              boxShadow: '0 4px 14px -2px rgba(99, 91, 255, 0.38)',
            }}
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round">
              <path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6" />
            </svg>
          </div>
          {(!collapsed || isMobile) && (
            <div className="min-w-0 leading-tight">
              <div className="truncate text-[15px] font-bold tracking-tight" style={{ color: 'var(--text)' }}>
                Smart Expense
              </div>
              <div className="text-[10px] font-semibold uppercase tracking-[0.08em]" style={{ color: 'var(--text-muted)' }}>
                Finance Tracker
              </div>
            </div>
          )}
        </div>
        {isMobile ? (
          <button
            onClick={onCloseMobile}
            className="flex h-8 w-8 items-center justify-center rounded-lg hover:opacity-80"
            style={{ color: 'var(--text-secondary)' }}
            aria-label="Close menu"
          >
            <X className="h-4 w-4" />
          </button>
        ) : (
          !collapsed && (
            <button
              onClick={onToggleCollapse}
              className="flex h-7 w-7 items-center justify-center rounded-lg transition-colors"
              style={{ color: 'var(--text-muted)' }}
              onMouseEnter={(e) => (e.currentTarget.style.background = 'var(--surface-subtle)')}
              onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
              title="Collapse sidebar"
              aria-label="Collapse sidebar"
            >
              <ChevronLeft className="h-4 w-4" />
            </button>
          )
        )}
      </div>

      {/* Quick Add */}
      <div className={`${collapsed && !isMobile ? 'px-2.5' : 'px-3'} pb-4`}>
        <button
          onClick={() => {
            onNewTransaction()
            onCloseMobile()
          }}
          className={`btn-primary flex w-full cursor-pointer items-center justify-center gap-2 rounded-xl text-[13px] font-semibold ${
            collapsed && !isMobile ? 'h-10 px-0' : 'h-10 px-3'
          }`}
          title="New Transaction"
        >
          <Plus className="h-4 w-4 shrink-0" />
          {(!collapsed || isMobile) && <span>New Transaction</span>}
        </button>
      </div>

      {/* Nav label */}
      {(!collapsed || isMobile) && (
        <div
          className="px-4 pb-2 text-[11px] font-semibold uppercase tracking-[0.07em]"
          style={{ color: 'var(--text-muted)' }}
        >
          Workspace
        </div>
      )}

      {/* Navigation items */}
      <nav className={`flex-1 space-y-1 overflow-y-auto ${collapsed && !isMobile ? 'px-2.5' : 'px-3'}`}>
        {NAV_ITEMS.map(({ id, label, icon: Icon }) => {
          const isActive = activePage === id
          return (
            <button
              key={id}
              onClick={() => handleNav(id)}
              title={collapsed && !isMobile ? label : undefined}
              className={`group relative flex w-full cursor-pointer items-center rounded-xl transition-all duration-150 ${
                collapsed && !isMobile ? 'justify-center px-0 py-2.5' : 'gap-3 px-3 py-2.5'
              }`}
              style={{
                background: isActive ? 'var(--primary-soft)' : 'transparent',
                color: isActive ? 'var(--primary)' : 'var(--text-secondary)',
                fontWeight: isActive ? 600 : 500,
              }}
              onMouseEnter={(e) => {
                if (!isActive) {
                  e.currentTarget.style.background = 'var(--surface-subtle)'
                  e.currentTarget.style.color = 'var(--text)'
                }
              }}
              onMouseLeave={(e) => {
                if (!isActive) {
                  e.currentTarget.style.background = 'transparent'
                  e.currentTarget.style.color = 'var(--text-secondary)'
                }
              }}
            >
              {isActive && (
                <span
                  className="absolute left-0 top-2 bottom-2 w-[3px] rounded-r-full"
                  style={{ background: 'var(--primary)' }}
                />
              )}
              <Icon className="h-[18px] w-[18px] shrink-0 transition-transform duration-150 group-hover:scale-105" />
              {(!collapsed || isMobile) && <span className="text-[13.5px]">{label}</span>}
            </button>
          )
        })}
      </nav>

      {/* Expand toggle when collapsed */}
      {!isMobile && collapsed && (
        <div className="px-2.5 pb-2">
          <button
            onClick={onToggleCollapse}
            className="flex h-9 w-full cursor-pointer items-center justify-center rounded-xl transition-colors"
            style={{ color: 'var(--text-muted)' }}
            onMouseEnter={(e) => (e.currentTarget.style.background = 'var(--surface-subtle)')}
            onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
            title="Expand sidebar"
            aria-label="Expand sidebar"
          >
            <ChevronRight className="h-4 w-4" />
          </button>
        </div>
      )}

      {/* User profile */}
      <div className={`border-t p-3`} style={{ borderColor: 'var(--border)' }}>
        <button
          onClick={() => handleNav('settings')}
          className={`flex w-full cursor-pointer items-center rounded-xl p-2 transition-colors ${
            collapsed && !isMobile ? 'justify-center' : 'gap-3'
          }`}
          style={{ background: 'var(--surface-subtle)' }}
          onMouseEnter={(e) => (e.currentTarget.style.background = 'var(--surface-hover)')}
          onMouseLeave={(e) => (e.currentTarget.style.background = 'var(--surface-subtle)')}
        >
          <div
            className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full text-[11px] font-bold text-white"
            style={{ background: 'linear-gradient(135deg, #635BFF 0%, #8B5CF6 100%)' }}
          >
            {initials}
          </div>
          {(!collapsed || isMobile) && (
            <div className="min-w-0 text-left leading-tight">
              <div className="truncate text-[13px] font-semibold" style={{ color: 'var(--text)' }}>
                {userName || 'User'}
              </div>
              <div className="truncate text-[11px]" style={{ color: 'var(--text-muted)' }}>
                {txCount} {txCount === 1 ? 'record' : 'records'}
              </div>
            </div>
          )}
        </button>
      </div>
    </div>
  )

  return (
    <>
      {/* Desktop Sidebar */}
      <aside
        className="hidden lg:block shrink-0 border-r transition-[width] duration-200 ease-out"
        style={{
          width: collapsed ? 76 : 252,
          background: 'var(--sidebar)',
          borderColor: 'var(--border)',
          position: 'sticky',
          top: 0,
          height: '100vh',
        }}
      >
        {sidebarBody(false)}
      </aside>

      {/* Mobile Slide-Over Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <div
            className="animate-backdrop absolute inset-0 bg-black/40 backdrop-blur-[2px]"
            onClick={onCloseMobile}
          />
          <aside
            className="absolute inset-y-0 left-0 w-[264px] border-r shadow-2xl"
            style={{ background: 'var(--sidebar)', borderColor: 'var(--border)' }}
          >
            {sidebarBody(true)}
          </aside>
        </div>
      )}

      {/* Mobile Bottom Navigation */}
      <nav
        className="fixed bottom-0 inset-x-0 z-40 flex items-center justify-around border-t px-1 py-1.5 backdrop-blur-md lg:hidden"
        style={{
          background: 'color-mix(in srgb, var(--surface) 92%, transparent)',
          borderColor: 'var(--border)',
        }}
      >
        {NAV_ITEMS.slice(0, 5).map(({ id, label, icon: Icon }) => {
          const isActive = activePage === id
          return (
            <button
              key={id}
              onClick={() => onNavigate(id)}
              className="flex flex-col items-center gap-0.5 rounded-xl px-2.5 py-1.5 text-[10px] font-medium transition-colors"
              style={{
                color: isActive ? 'var(--primary)' : 'var(--text-muted)',
              }}
            >
              <Icon className="h-[19px] w-[19px]" />
              <span>{label === 'Transactions' ? 'Ledger' : label}</span>
            </button>
          )
        })}
      </nav>
    </>
  )
}
