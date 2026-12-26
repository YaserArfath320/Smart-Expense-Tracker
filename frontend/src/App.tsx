import { useCallback, useEffect, useState } from 'react'
import { flushSync } from 'react-dom'
import { api } from './api'
import type { AppSettings, AppState, PageId, ToastItem, Transaction, TransactionPayload, TxType } from './types'
import { Sidebar } from './components/Sidebar'
import { TransactionModal } from './components/TransactionModal'
import { ToastStack } from './components/Toast'
import { Dashboard } from './pages/Dashboard'
import { Transactions } from './pages/Transactions'
import { Analytics } from './pages/Analytics'
import { Budgets } from './pages/Budgets'
import { Categories } from './pages/Categories'
import { Settings } from './pages/Settings'

function LoadingSkeleton() {
  return (
    <div className="mx-auto max-w-[1360px] space-y-6 p-6 lg:p-8">
      <div className="flex items-center justify-between">
        <div className="space-y-2">
          <div className="skeleton h-7 w-56" />
          <div className="skeleton h-4 w-40" />
        </div>
        <div className="skeleton h-10 w-64 rounded-full" />
      </div>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="skeleton h-32 rounded-2xl" />
        ))}
      </div>
      <div className="grid grid-cols-1 gap-5 xl:grid-cols-12">
        <div className="skeleton h-72 rounded-2xl xl:col-span-7" />
        <div className="skeleton h-72 rounded-2xl xl:col-span-5" />
      </div>
    </div>
  )
}

export default function App() {
  const [state, setState] = useState<AppState | null>(null)
  const [loadError, setLoadError] = useState('')
  const [activePage, setActivePage] = useState<PageId>('dashboard')
  const [sidebarCollapsed, setSidebarCollapsed] = useState(false)
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)
  const [darkMode, setDarkMode] = useState<boolean>(() => {
    try {
      return localStorage.getItem('smart-expense-theme') === 'dark'
    } catch {
      return false
    }
  })

  // Modal state
  const [modalOpen, setModalOpen] = useState(false)
  const [modalType, setModalType] = useState<TxType>('Expense')
  const [editingTx, setEditingTx] = useState<Transaction | null>(null)

  // Toasts
  const [toasts, setToasts] = useState<ToastItem[]>([])
  const pushToast = useCallback((message: string, tone: ToastItem['tone'] = 'success') => {
    const id = Date.now() + Math.floor(Math.random() * 1000)
    setToasts((prev) => [...prev, { id, message, tone }])
    window.setTimeout(() => {
      setToasts((prev) => prev.filter((t) => t.id !== id))
    }, 3400)
  }, [])

  // Sync dark class cleanly without flicker
  const applyThemeClass = useCallback((dark: boolean) => {
    document.documentElement.classList.toggle('dark', dark)
    try {
      localStorage.setItem('smart-expense-theme', dark ? 'dark' : 'light')
    } catch {
      // ignore storage errors
    }
  }, [])

  useEffect(() => {
    applyThemeClass(darkMode)
  }, [darkMode, applyThemeClass])

  useEffect(() => {
    api
      .getState()
      .then((data) => {
        setState(data)
        const storedPref = localStorage.getItem('smart-expense-theme')
        if (storedPref === null) {
          setDarkMode(Boolean(data.settings.dark_mode))
        }
      })
      .catch((err) => {
        setLoadError(err instanceof Error ? err.message : 'Unable to connect to backend API.')
      })
  }, [])

  const handleToggleDarkMode = useCallback(
    (e?: React.MouseEvent<HTMLButtonElement>) => {
      const next = !darkMode
      const prefersReduced =
        typeof window !== 'undefined' &&
        window.matchMedia('(prefers-reduced-motion: reduce)').matches

      const doc = document as Document & {
        startViewTransition?: (cb: () => void) => {
          ready: Promise<void>
          finished: Promise<void>
        }
      }

      const commit = () => {
        applyThemeClass(next)
        flushSync(() => {
          setDarkMode(next)
        })
        api.updateSettings({ dark_mode: next }).then(setState).catch(() => {})
      }

      if (prefersReduced) {
        commit()
        return
      }

      // Smooth expanding circular reveal from the clicked toggle button
      if (doc.startViewTransition && e?.currentTarget) {
        const rect = e.currentTarget.getBoundingClientRect()
        const x = rect.left + rect.width / 2
        const y = rect.top + rect.height / 2
        const endRadius = Math.hypot(
          Math.max(x, window.innerWidth - x),
          Math.max(y, window.innerHeight - y),
        )

        const vt = doc.startViewTransition(commit)
        vt.ready
          .then(() => {
            document.documentElement.animate(
              {
                clipPath: [
                  `circle(0px at ${x}px ${y}px)`,
                  `circle(${endRadius}px at ${x}px ${y}px)`,
                ],
              },
              {
                duration: 620,
                easing: 'cubic-bezier(0.22, 1, 0.36, 1)',
                pseudoElement: '::view-transition-new(root)',
              },
            )
          })
          .catch(() => {})
        return
      }

      // Graceful synchronized crossfade fallback
      document.documentElement.classList.add('theme-transitioning')
      commit()
      window.setTimeout(() => {
        document.documentElement.classList.remove('theme-transitioning')
      }, 560)
    },
    [darkMode, applyThemeClass],
  )

  const openAddModal = (type: TxType = 'Expense') => {
    setEditingTx(null)
    setModalType(type)
    setModalOpen(true)
  }

  const openEditModal = (tx: Transaction) => {
    setEditingTx(tx)
    setModalType(tx.type)
    setModalOpen(true)
  }

  const handleSaveTransaction = async (payload: TransactionPayload, editId?: number) => {
    if (editId !== undefined) {
      const next = await api.updateTransaction(editId, payload)
      setState(next)
      pushToast(`Updated "${payload.description}".`, 'success')
    } else {
      const next = await api.addTransaction(payload)
      setState(next)
      pushToast(`Added ${payload.type.toLowerCase()}: "${payload.description}".`, 'success')
    }
  }

  const handleDeleteById = async (id: number) => {
    const next = await api.deleteTransaction(id)
    setState(next)
    pushToast('Transaction deleted.', 'info')
  }

  const handleDeleteTx = async (tx: Transaction) => {
    try {
      await handleDeleteById(tx.id)
    } catch (err) {
      pushToast(err instanceof Error ? err.message : 'Delete failed.', 'error')
    }
  }

  const handleSaveSettings = async (patch: Partial<AppSettings>, message = 'Settings saved.') => {
    try {
      const next = await api.updateSettings(patch)
      setState(next)
      pushToast(message, 'success')
    } catch (err) {
      pushToast(err instanceof Error ? err.message : 'Could not save settings.', 'error')
    }
  }

  const handleAddCategory = async (name: string, type: TxType) => {
    const next = await api.addCategory(name, type)
    setState(next)
    pushToast(`Added ${type.toLowerCase()} category "${name}".`, 'success')
  }

  const handleImportCsv = async (file: File, mode: 'append' | 'replace') => {
    try {
      const next = await api.importCsv(file, mode)
      setState(next)
      const skippedNote = next.skipped_count ? ` (${next.skipped_count} skipped)` : ''
      pushToast(`Imported ${next.imported_count ?? 0} record(s)${skippedNote}.`, 'success')
    } catch (err) {
      pushToast(err instanceof Error ? err.message : 'CSV import failed.', 'error')
    }
  }

  if (loadError) {
    return (
      <div className="flex min-h-screen items-center justify-center p-6" style={{ background: 'var(--bg)' }}>
        <div className="surface-card max-w-md p-6 text-center">
          <h1 className="text-[18px] font-bold" style={{ color: 'var(--text)' }}>
            Backend unavailable
          </h1>
          <p className="mt-2 text-[13px]" style={{ color: 'var(--text-secondary)' }}>
            {loadError}. Make sure the FastAPI server is running on port 8000.
          </p>
          <button
            onClick={() => window.location.reload()}
            className="btn-primary mt-4 cursor-pointer rounded-xl px-4 py-2 text-[13px] font-semibold"
          >
            Retry
          </button>
        </div>
      </div>
    )
  }

  if (!state) {
    return (
      <div className="min-h-screen" style={{ background: 'var(--bg)' }}>
        <LoadingSkeleton />
      </div>
    )
  }

  const { transactions, settings, expense_categories, income_categories, payment_methods, alerts } = state
  const currency = settings.currency || '₹'
  const userName = settings.user_name || 'Yaser'

  return (
    <div className="flex min-h-screen" style={{ background: 'var(--bg)' }}>
      <Sidebar
        activePage={activePage}
        onNavigate={setActivePage}
        onNewTransaction={() => openAddModal('Expense')}
        collapsed={sidebarCollapsed}
        onToggleCollapse={() => setSidebarCollapsed((c) => !c)}
        mobileOpen={mobileMenuOpen}
        onCloseMobile={() => setMobileMenuOpen(false)}
        userName={userName}
        txCount={transactions.length}
      />

      <main className="min-w-0 flex-1 pb-24 lg:pb-10">
        <div className="mx-auto max-w-[1360px] px-4 pt-5 sm:px-6 lg:px-9 lg:pt-7">
          {activePage === 'dashboard' && (
            <Dashboard
              transactions={transactions}
              currency={currency}
              userName={userName}
              darkMode={darkMode}
              alerts={alerts}
              onToggleDarkMode={handleToggleDarkMode}
              onOpenMobileMenu={() => setMobileMenuOpen(true)}
              onNavigate={setActivePage}
              onOpenAdd={openAddModal}
              onEdit={openEditModal}
              onDelete={handleDeleteTx}
            />
          )}
          {activePage === 'transactions' && (
            <Transactions
              transactions={transactions}
              expenseCategories={expense_categories}
              incomeCategories={income_categories}
              currency={currency}
              userName={userName}
              darkMode={darkMode}
              alerts={alerts}
              onToggleDarkMode={handleToggleDarkMode}
              onOpenMobileMenu={() => setMobileMenuOpen(true)}
              onNavigate={setActivePage}
              onOpenAdd={openAddModal}
              onEdit={openEditModal}
              onDelete={handleDeleteTx}
            />
          )}
          {activePage === 'analytics' && (
            <Analytics
              transactions={transactions}
              currency={currency}
              userName={userName}
              darkMode={darkMode}
              alerts={alerts}
              onToggleDarkMode={handleToggleDarkMode}
              onOpenMobileMenu={() => setMobileMenuOpen(true)}
              onNavigate={setActivePage}
            />
          )}
          {activePage === 'budgets' && (
            <Budgets
              transactions={transactions}
              settings={settings}
              expenseCategories={expense_categories}
              userName={userName}
              darkMode={darkMode}
              alerts={alerts}
              onToggleDarkMode={handleToggleDarkMode}
              onOpenMobileMenu={() => setMobileMenuOpen(true)}
              onNavigate={setActivePage}
              onSaveSettings={handleSaveSettings}
              onEdit={openEditModal}
              onDelete={handleDeleteTx}
            />
          )}
          {activePage === 'categories' && (
            <Categories
              transactions={transactions}
              expenseCategories={expense_categories}
              incomeCategories={income_categories}
              currency={currency}
              userName={userName}
              darkMode={darkMode}
              alerts={alerts}
              onToggleDarkMode={handleToggleDarkMode}
              onOpenMobileMenu={() => setMobileMenuOpen(true)}
              onNavigate={setActivePage}
              onAddCategory={handleAddCategory}
            />
          )}
          {activePage === 'settings' && (
            <Settings
              settings={settings}
              txCount={transactions.length}
              darkMode={darkMode}
              alerts={alerts}
              onToggleDarkMode={handleToggleDarkMode}
              onOpenMobileMenu={() => setMobileMenuOpen(true)}
              onNavigate={setActivePage}
              onSaveSettings={handleSaveSettings}
              onImportCsv={handleImportCsv}
            />
          )}
        </div>
      </main>

      <TransactionModal
        open={modalOpen}
        initialType={modalType}
        editing={editingTx}
        expenseCategories={expense_categories}
        incomeCategories={income_categories}
        paymentMethods={payment_methods}
        currency={currency}
        onClose={() => setModalOpen(false)}
        onSubmit={handleSaveTransaction}
        onDelete={handleDeleteById}
      />

      <ToastStack
        toasts={toasts}
        onDismiss={(id) => setToasts((prev) => prev.filter((t) => t.id !== id))}
      />
    </div>
  )
}
