import { useEffect, useMemo, useState } from 'react'
import { AlertTriangle, CheckCircle2, Save, ShieldAlert } from 'lucide-react'
import type { AlertItem, AppSettings, PageId, Transaction } from '../types'
import { formatMoney, getAvailableMonths, getCategoryStyle } from '../lib/format'
import { Header } from '../components/Header'
import { TransactionTable } from '../components/TransactionTable'

interface BudgetsProps {
  transactions: Transaction[]
  settings: AppSettings
  expenseCategories: string[]
  userName: string
  darkMode: boolean
  alerts: AlertItem[]
  onToggleDarkMode: (e?: React.MouseEvent<HTMLButtonElement>) => void
  onOpenMobileMenu: () => void
  onNavigate: (page: PageId) => void
  onSaveSettings: (patch: Partial<AppSettings>, message?: string) => Promise<void>
  onEdit: (tx: Transaction) => void
  onDelete: (tx: Transaction) => void
}

export function Budgets({
  transactions,
  settings,
  expenseCategories,
  userName,
  darkMode,
  alerts,
  onToggleDarkMode,
  onOpenMobileMenu,
  onNavigate,
  onSaveSettings,
  onEdit,
  onDelete,
}: BudgetsProps) {
  const currency = settings.currency || '₹'
  const months = useMemo(() => getAvailableMonths(transactions), [transactions])
  const [selectedMonth, setSelectedMonth] = useState(months[0] ?? '')
  const [budgetInput, setBudgetInput] = useState(String(settings.monthly_budget || ''))
  const [catLimits, setCatLimits] = useState<Record<string, string>>({})

  useEffect(() => {
    setBudgetInput(settings.monthly_budget > 0 ? String(settings.monthly_budget) : '')
  }, [settings.monthly_budget])

  useEffect(() => {
    const map: Record<string, string> = {}
    for (const c of expenseCategories) {
      const val = settings.category_budgets?.[c] ?? 0
      map[c] = val > 0 ? String(val) : ''
    }
    setCatLimits(map)
  }, [expenseCategories, settings.category_budgets])

  const monthExpenses = useMemo(
    () => transactions.filter((t) => t.type === 'Expense' && t.date.startsWith(selectedMonth)),
    [transactions, selectedMonth],
  )

  const spent = monthExpenses.reduce((s, t) => s + t.amount, 0)
  const budget = Math.max(0, Number(budgetInput) || 0)
  const remaining = budget - spent
  const pct = budget > 0 ? (spent / budget) * 100 : 0

  const spentByCat = useMemo(() => {
    const m: Record<string, number> = {}
    for (const t of monthExpenses) m[t.category] = (m[t.category] ?? 0) + t.amount
    return m
  }, [monthExpenses])

  const handleSaveBudget = async () => {
    await onSaveSettings({ monthly_budget: Math.max(0, Number(budgetInput) || 0) }, 'Monthly budget saved.')
  }

  const handleSaveCatLimits = async () => {
    const parsed: Record<string, number> = {}
    for (const c of expenseCategories) {
      parsed[c] = Math.max(0, Number(catLimits[c]) || 0)
    }
    await onSaveSettings({ category_budgets: parsed }, 'Category limits saved.')
  }

  return (
    <div className="animate-page space-y-5">
      <Header
        title="Budgets"
        subtitle="Set monthly spending targets and stay ahead of your limits"
        userName={userName}
        darkMode={darkMode}
        onToggleDarkMode={onToggleDarkMode}
        onOpenMobileMenu={onOpenMobileMenu}
        alerts={alerts}
        showSearch={false}
        onOpenProfile={() => onNavigate('settings')}
      />

      {/* Overall budget */}
      <div className="surface-card p-6">
        <div className="mb-5 flex flex-wrap items-end justify-between gap-4">
          <div className="flex flex-wrap items-end gap-3">
            <div>
              <label className="mb-1.5 block text-[12px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
                Month
              </label>
              <select
                value={selectedMonth}
                onChange={(e) => setSelectedMonth(e.target.value)}
                className="fx-input cursor-pointer w-40"
              >
                {months.map((m) => (
                  <option key={m} value={m}>
                    {m}
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1.5 block text-[12px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
                Monthly Budget ({currency})
              </label>
              <input
                type="number"
                min="0"
                step="500"
                value={budgetInput}
                onChange={(e) => setBudgetInput(e.target.value)}
                placeholder="e.g., 25000"
                className="fx-input tabular-nums w-48 font-semibold"
              />
            </div>
            <button
              onClick={handleSaveBudget}
              className="btn-primary flex cursor-pointer items-center gap-2 rounded-xl px-4 py-2.5 text-[13px] font-semibold"
            >
              <Save className="h-4 w-4" />
              Save Budget
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
          <div className="rounded-xl p-4" style={{ background: 'var(--surface-subtle)' }}>
            <div className="text-[12px] font-medium" style={{ color: 'var(--text-secondary)' }}>
              Monthly Target
            </div>
            <div className="tabular-nums mt-1 text-[22px] font-bold" style={{ color: 'var(--text)' }}>
              {formatMoney(budget, currency)}
            </div>
          </div>
          <div className="rounded-xl p-4" style={{ background: 'var(--surface-subtle)' }}>
            <div className="text-[12px] font-medium" style={{ color: 'var(--text-secondary)' }}>
              Spent ({selectedMonth})
            </div>
            <div className="tabular-nums mt-1 text-[22px] font-bold" style={{ color: 'var(--text)' }}>
              {formatMoney(spent, currency)}
            </div>
          </div>
          <div className="rounded-xl p-4" style={{ background: 'var(--surface-subtle)' }}>
            <div className="text-[12px] font-medium" style={{ color: 'var(--text-secondary)' }}>
              Remaining
            </div>
            <div
              className="tabular-nums mt-1 text-[22px] font-bold"
              style={{ color: remaining < 0 && budget > 0 ? 'var(--danger)' : 'var(--text)' }}
            >
              {formatMoney(remaining, currency)}
            </div>
          </div>
        </div>

        {budget > 0 && (
          <div className="mt-5 space-y-3">
            <div className="flex items-center justify-between text-[12.5px]">
              <span className="font-medium" style={{ color: 'var(--text-secondary)' }}>
                Budget utilization
              </span>
              <span className="tabular-nums font-bold" style={{ color: 'var(--text)' }}>
                {pct.toFixed(1)}%
              </span>
            </div>
            <div className="h-2.5 w-full overflow-hidden rounded-full" style={{ background: 'var(--surface-subtle)' }}>
              <div
                className="h-full rounded-full transition-all duration-500"
                style={{
                  width: `${Math.min(pct, 100)}%`,
                  background:
                    spent > budget
                      ? 'var(--danger)'
                      : pct >= 80
                        ? 'var(--warning)'
                        : 'linear-gradient(90deg, var(--primary), var(--secondary))',
                }}
              />
            </div>

            {spent > budget ? (
              <div
                className="flex items-center gap-2.5 rounded-xl px-4 py-3 text-[13px] font-medium"
                style={{ background: 'var(--danger-soft)', color: 'var(--danger)' }}
              >
                <ShieldAlert className="h-4 w-4 shrink-0" />
                Budget exceeded by {formatMoney(spent - budget, currency)}.
              </div>
            ) : pct >= 80 ? (
              <div
                className="flex items-center gap-2.5 rounded-xl px-4 py-3 text-[13px] font-medium"
                style={{ background: 'var(--warning-soft)', color: 'var(--warning)' }}
              >
                <AlertTriangle className="h-4 w-4 shrink-0" />
                You have used {pct.toFixed(0)}% of your monthly budget.
              </div>
            ) : (
              <div
                className="flex items-center gap-2.5 rounded-xl px-4 py-3 text-[13px] font-medium"
                style={{ background: 'var(--success-soft)', color: 'var(--success)' }}
              >
                <CheckCircle2 className="h-4 w-4 shrink-0" />
                On track with {formatMoney(remaining, currency)} remaining this month.
              </div>
            )}
          </div>
        )}
      </div>

      {/* Category budgets */}
      <div className="surface-card p-6">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-[15px] font-semibold" style={{ color: 'var(--text)' }}>
              Category Budgets
            </h2>
            <p className="mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
              Optional monthly limits per spending category
            </p>
          </div>
          <button
            onClick={handleSaveCatLimits}
            className="btn-secondary flex cursor-pointer items-center gap-1.5 rounded-xl px-3.5 py-2 text-[12.5px] font-semibold"
          >
            <Save className="h-3.5 w-3.5" />
            Save Limits
          </button>
        </div>
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {expenseCategories.map((cat) => {
            const style = getCategoryStyle(cat)
            const Icon = style.icon
            const catSpent = spentByCat[cat] ?? 0
            const catLimit = Math.max(0, Number(catLimits[cat]) || 0)
            const catPct = catLimit > 0 ? Math.min((catSpent / catLimit) * 100, 100) : 0
            const barColor =
              catLimit > 0 && catSpent > catLimit
                ? 'var(--danger)'
                : catLimit > 0 && catSpent >= 0.8 * catLimit
                  ? 'var(--warning)'
                  : style.color

            return (
              <div
                key={cat}
                className="rounded-xl border p-4"
                style={{ borderColor: 'var(--border)', background: 'var(--surface-subtle)' }}
              >
                <div className="mb-3 flex items-center justify-between gap-2">
                  <span className="flex items-center gap-2.5 text-[13.5px] font-semibold" style={{ color: 'var(--text)' }}>
                    <span
                      className="flex h-8 w-8 items-center justify-center rounded-lg"
                      style={{ background: style.soft, color: style.color }}
                    >
                      <Icon className="h-4 w-4" />
                    </span>
                    {cat}
                  </span>
                  <input
                    type="number"
                    min="0"
                    step="500"
                    placeholder="No limit"
                    value={catLimits[cat] ?? ''}
                    onChange={(e) => setCatLimits((prev) => ({ ...prev, [cat]: e.target.value }))}
                    className="fx-input tabular-nums w-28 py-1.5 text-right text-[12.5px] font-semibold"
                  />
                </div>
                <div className="h-2 w-full overflow-hidden rounded-full" style={{ background: 'var(--border)' }}>
                  <div
                    className="h-full rounded-full transition-all duration-500"
                    style={{ width: `${catPct}%`, background: barColor }}
                  />
                </div>
                <div className="mt-2 flex justify-between text-[11.5px] tabular-nums" style={{ color: 'var(--text-secondary)' }}>
                  <span>Spent: {formatMoney(catSpent, currency)}</span>
                  <span>{catLimit > 0 ? `${catPct.toFixed(0)}% used` : 'No limit set'}</span>
                </div>
              </div>
            )
          })}
        </div>
      </div>

      {/* Month's expenses */}
      <div className="surface-card p-5">
        <h2 className="mb-3 text-[15px] font-semibold" style={{ color: 'var(--text)' }}>
          Expenses in {selectedMonth}
        </h2>
        <TransactionTable
          transactions={monthExpenses}
          currency={currency}
          onEdit={onEdit}
          onDelete={onDelete}
          emptyTitle="No expenses for this month"
          emptySubtitle={`You haven't recorded any expenses during ${selectedMonth}.`}
        />
      </div>
    </div>
  )
}
