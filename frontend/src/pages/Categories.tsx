import { useMemo, useState } from 'react'
import { Plus } from 'lucide-react'
import type { AlertItem, PageId, Transaction, TxType } from '../types'
import { formatMoney, getCategoryStyle } from '../lib/format'
import { Header } from '../components/Header'

interface CategoriesProps {
  transactions: Transaction[]
  expenseCategories: string[]
  incomeCategories: string[]
  currency: string
  userName: string
  darkMode: boolean
  alerts: AlertItem[]
  onToggleDarkMode: (e?: React.MouseEvent<HTMLButtonElement>) => void
  onOpenMobileMenu: () => void
  onNavigate: (page: PageId) => void
  onAddCategory: (name: string, type: TxType) => Promise<void>
}

export function Categories({
  transactions,
  expenseCategories,
  incomeCategories,
  currency,
  userName,
  darkMode,
  alerts,
  onToggleDarkMode,
  onOpenMobileMenu,
  onNavigate,
  onAddCategory,
}: CategoriesProps) {
  const [viewType, setViewType] = useState<TxType>('Expense')
  const [newName, setNewName] = useState('')
  const [newType, setNewType] = useState<TxType>('Expense')
  const [error, setError] = useState('')

  const categories = viewType === 'Expense' ? expenseCategories : incomeCategories

  const stats = useMemo(() => {
    const subset = transactions.filter((t) => t.type === viewType)
    const total = subset.reduce((s, t) => s + t.amount, 0)
    const map: Record<string, { amount: number; count: number }> = {}
    for (const t of subset) {
      const cur = map[t.category] ?? { amount: 0, count: 0 }
      cur.amount += t.amount
      cur.count += 1
      map[t.category] = cur
    }
    return { total, map }
  }, [transactions, viewType])

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!newName.trim()) {
      setError('Please enter a category name.')
      return
    }
    setError('')
    try {
      await onAddCategory(newName.trim(), newType)
      setNewName('')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to add category.')
    }
  }

  return (
    <div className="animate-page space-y-5">
      <Header
        title="Categories"
        subtitle="Organize your expenses and income with custom categories"
        userName={userName}
        darkMode={darkMode}
        onToggleDarkMode={onToggleDarkMode}
        onOpenMobileMenu={onOpenMobileMenu}
        alerts={alerts}
        showSearch={false}
        onOpenProfile={() => onNavigate('settings')}
      />

      <div className="inline-flex rounded-xl p-1" style={{ background: 'var(--surface-subtle)' }}>
        {(['Expense', 'Income'] as TxType[]).map((opt) => {
          const active = viewType === opt
          return (
            <button
              key={opt}
              onClick={() => setViewType(opt)}
              className="cursor-pointer rounded-lg px-4 py-1.5 text-[13px] font-semibold transition-all"
              style={{
                background: active ? 'var(--surface)' : 'transparent',
                color: active ? 'var(--primary)' : 'var(--text-secondary)',
                boxShadow: active ? 'var(--shadow-card)' : 'none',
              }}
            >
              {opt} Categories
            </button>
          )
        })}
      </div>

      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {categories.map((cat) => {
          const style = getCategoryStyle(cat)
          const Icon = style.icon
          const info = stats.map[cat] ?? { amount: 0, count: 0 }
          const share = stats.total > 0 ? (info.amount / stats.total) * 100 : 0
          return (
            <div key={cat} className="surface-card surface-card-hover p-5">
              <div className="mb-4 flex items-center gap-3">
                <span
                  className="flex h-10 w-10 items-center justify-center rounded-xl"
                  style={{ background: style.soft, color: style.color }}
                >
                  <Icon className="h-[19px] w-[19px]" />
                </span>
                <div className="min-w-0">
                  <div className="truncate text-[14.5px] font-semibold" style={{ color: 'var(--text)' }}>
                    {cat}
                  </div>
                  <div className="text-[11.5px]" style={{ color: 'var(--text-muted)' }}>
                    {info.count} {info.count === 1 ? 'transaction' : 'transactions'}
                  </div>
                </div>
              </div>
              <div className="tabular-nums mb-3 text-[22px] font-bold tracking-tight" style={{ color: 'var(--text)' }}>
                {formatMoney(info.amount, currency)}
              </div>
              <div className="h-1.5 w-full overflow-hidden rounded-full" style={{ background: 'var(--surface-subtle)' }}>
                <div
                  className="h-full rounded-full transition-all duration-500"
                  style={{ width: `${share}%`, background: style.color }}
                />
              </div>
              <div className="mt-2 text-right text-[11.5px] tabular-nums font-semibold" style={{ color: 'var(--text-secondary)' }}>
                {share.toFixed(1)}% of {viewType.toLowerCase()}s
              </div>
            </div>
          )
        })}
      </div>

      {/* Add custom category */}
      <form onSubmit={handleAdd} className="surface-card p-6">
        <h2 className="text-[15px] font-semibold" style={{ color: 'var(--text)' }}>
          Add Custom Category
        </h2>
        <p className="mb-4 mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
          Tailor categories for subscriptions, rent, side projects, or savings goals
        </p>
        <div className="flex flex-wrap items-end gap-3">
          <div className="min-w-[220px] flex-1">
            <label className="mb-1.5 block text-[12px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
              Category Name
            </label>
            <input
              type="text"
              value={newName}
              onChange={(e) => setNewName(e.target.value)}
              placeholder="e.g., Subscriptions, Gym, Bonus"
              className="fx-input"
            />
          </div>
          <div className="w-40">
            <label className="mb-1.5 block text-[12px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
              Type
            </label>
            <select
              value={newType}
              onChange={(e) => setNewType(e.target.value as TxType)}
              className="fx-input cursor-pointer"
            >
              <option value="Expense">Expense</option>
              <option value="Income">Income</option>
            </select>
          </div>
          <button
            type="submit"
            className="btn-primary flex cursor-pointer items-center gap-2 rounded-xl px-4 py-2.5 text-[13px] font-semibold"
          >
            <Plus className="h-4 w-4" />
            Add Category
          </button>
        </div>
        {error && (
          <p className="mt-2.5 text-[12.5px] font-medium" style={{ color: 'var(--danger)' }}>
            {error}
          </p>
        )}
      </form>
    </div>
  )
}
