import { useMemo, useState } from 'react'
import type { AlertItem, PageId, Transaction } from '../types'
import { buildCategoryBreakdown, formatMoney } from '../lib/format'
import { Header } from '../components/Header'
import { ExpenseDonutChart, IncomeExpenseChart, SpendingTrendChart } from '../components/Charts'

interface AnalyticsProps {
  transactions: Transaction[]
  currency: string
  userName: string
  darkMode: boolean
  alerts: AlertItem[]
  onToggleDarkMode: (e?: React.MouseEvent<HTMLButtonElement>) => void
  onOpenMobileMenu: () => void
  onNavigate: (page: PageId) => void
}

export function Analytics({
  transactions,
  currency,
  userName,
  darkMode,
  alerts,
  onToggleDarkMode,
  onOpenMobileMenu,
  onNavigate,
}: AnalyticsProps) {
  const [granularity, setGranularity] = useState<'Daily' | 'Weekly' | 'Monthly'>('Monthly')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')

  const filtered = useMemo(() => {
    return transactions.filter((t) => {
      if (startDate && t.date && t.date < startDate) return false
      if (endDate && t.date && t.date > endDate) return false
      return true
    })
  }, [transactions, startDate, endDate])

  const stats = useMemo(() => {
    const expenses = filtered.filter((t) => t.type === 'Expense')
    const income = filtered.filter((t) => t.type === 'Income')
    const totalExp = expenses.reduce((s, t) => s + t.amount, 0)
    const totalInc = income.reduce((s, t) => s + t.amount, 0)
    const avgExp = expenses.length ? totalExp / expenses.length : 0
    const maxExp = expenses.length ? Math.max(...expenses.map((t) => t.amount)) : 0
    const savingsRate = totalInc > 0 ? ((totalInc - totalExp) / totalInc) * 100 : null
    const breakdown = buildCategoryBreakdown(filtered, 'Expense')
    const topCat = breakdown[0]?.category ?? '—'
    return { avgExp, maxExp, savingsRate, topCat, breakdown }
  }, [filtered])

  return (
    <div className="animate-page space-y-5">
      <Header
        title="Analytics"
        subtitle="Understand cashflow velocity, spending concentration, and trends"
        userName={userName}
        darkMode={darkMode}
        onToggleDarkMode={onToggleDarkMode}
        onOpenMobileMenu={onOpenMobileMenu}
        alerts={alerts}
        showSearch={false}
        onOpenProfile={() => onNavigate('settings')}
      />

      {/* Controls */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2.5">
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            className="fx-input w-auto"
            title="Start date"
          />
          <span className="text-[12.5px]" style={{ color: 'var(--text-muted)' }}>
            to
          </span>
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            className="fx-input w-auto"
            title="End date"
          />
        </div>
        <div className="flex rounded-xl p-1" style={{ background: 'var(--surface-subtle)' }}>
          {(['Daily', 'Weekly', 'Monthly'] as const).map((opt) => {
            const active = granularity === opt
            return (
              <button
                key={opt}
                onClick={() => setGranularity(opt)}
                className="cursor-pointer rounded-lg px-3.5 py-1.5 text-[12px] font-semibold transition-all"
                style={{
                  background: active ? 'var(--surface)' : 'transparent',
                  color: active ? 'var(--primary)' : 'var(--text-secondary)',
                  boxShadow: active ? 'var(--shadow-card)' : 'none',
                }}
              >
                {opt}
              </button>
            )
          })}
        </div>
      </div>

      {/* Stat strip */}
      <div className="grid grid-cols-2 gap-4 xl:grid-cols-4">
        <div className="surface-card p-4.5">
          <div className="text-[12px] font-medium" style={{ color: 'var(--text-secondary)' }}>
            Average Expense
          </div>
          <div className="tabular-nums mt-1.5 text-[22px] font-bold" style={{ color: 'var(--text)' }}>
            {formatMoney(stats.avgExp, currency)}
          </div>
        </div>
        <div className="surface-card p-4.5">
          <div className="text-[12px] font-medium" style={{ color: 'var(--text-secondary)' }}>
            Highest Expense
          </div>
          <div className="tabular-nums mt-1.5 text-[22px] font-bold" style={{ color: 'var(--text)' }}>
            {formatMoney(stats.maxExp, currency)}
          </div>
        </div>
        <div className="surface-card p-4.5">
          <div className="text-[12px] font-medium" style={{ color: 'var(--text-secondary)' }}>
            Savings Rate
          </div>
          <div className="tabular-nums mt-1.5 text-[22px] font-bold" style={{ color: 'var(--text)' }}>
            {stats.savingsRate !== null ? `${stats.savingsRate.toFixed(1)}%` : '—'}
          </div>
        </div>
        <div className="surface-card p-4.5">
          <div className="text-[12px] font-medium" style={{ color: 'var(--text-secondary)' }}>
            Top Category
          </div>
          <div className="mt-1.5 truncate text-[22px] font-bold" style={{ color: 'var(--text)' }}>
            {stats.topCat}
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 gap-5 xl:grid-cols-12">
        <div className="surface-card p-5 xl:col-span-7">
          <h2 className="text-[15px] font-semibold" style={{ color: 'var(--text)' }}>
            Income vs Expenses
          </h2>
          <p className="mb-4 mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
            Monthly cashflow breakdown
          </p>
          <IncomeExpenseChart transactions={filtered} currency={currency} />
        </div>
        <div className="surface-card p-5 xl:col-span-5">
          <h2 className="text-[15px] font-semibold" style={{ color: 'var(--text)' }}>
            Expense Distribution
          </h2>
          <p className="mb-3 mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
            Share of total expenses
          </p>
          <ExpenseDonutChart transactions={filtered} currency={currency} />
        </div>
      </div>

      <div className="surface-card p-5">
        <h2 className="text-[15px] font-semibold" style={{ color: 'var(--text)' }}>
          {granularity} Spending Trend
        </h2>
        <p className="mb-4 mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
          Expense trajectory across selected date range
        </p>
        <SpendingTrendChart transactions={filtered} currency={currency} granularity={granularity} />
      </div>

      {/* Category summary table */}
      {stats.breakdown.length > 0 && (
        <div className="surface-card overflow-hidden">
          <div className="border-b px-5 py-4" style={{ borderColor: 'var(--border)' }}>
            <h2 className="text-[15px] font-semibold" style={{ color: 'var(--text)' }}>
              Category Breakdown Summary
            </h2>
          </div>
          <div className="divide-y" style={{ borderColor: 'var(--border)' }}>
            {stats.breakdown.map((item) => (
              <div key={item.category} className="grid grid-cols-12 items-center gap-4 px-5 py-3.5 text-[13px]">
                <div className="col-span-4 sm:col-span-3 flex items-center gap-2.5 font-semibold" style={{ color: 'var(--text)' }}>
                  <span className="h-2.5 w-2.5 rounded-sm shrink-0" style={{ background: item.color }} />
                  <span className="truncate">{item.category}</span>
                </div>
                <div className="hidden sm:block sm:col-span-5">
                  <div className="h-2 w-full overflow-hidden rounded-full" style={{ background: 'var(--surface-subtle)' }}>
                    <div
                      className="h-full rounded-full transition-all duration-500"
                      style={{ width: `${item.share}%`, background: item.color }}
                    />
                  </div>
                </div>
                <div className="col-span-4 sm:col-span-2 text-right tabular-nums" style={{ color: 'var(--text-secondary)' }}>
                  {item.count} {item.count === 1 ? 'tx' : 'txs'}
                </div>
                <div className="col-span-4 sm:col-span-2 text-right tabular-nums font-bold" style={{ color: 'var(--text)' }}>
                  {formatMoney(item.amount, currency)}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
