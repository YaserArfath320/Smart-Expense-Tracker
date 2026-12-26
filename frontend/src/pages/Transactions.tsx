import { useMemo, useState } from 'react'
import { Download, Plus, RotateCcw, Search } from 'lucide-react'
import type { AlertItem, PageId, Transaction, TxType } from '../types'
import { api } from '../api'
import { formatMoney } from '../lib/format'
import { Header } from '../components/Header'
import { TransactionTable } from '../components/TransactionTable'

interface TransactionsProps {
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
  onOpenAdd: (type: TxType) => void
  onEdit: (tx: Transaction) => void
  onDelete: (tx: Transaction) => void
}

export function Transactions({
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
  onOpenAdd,
  onEdit,
  onDelete,
}: TransactionsProps) {
  const [query, setQuery] = useState('')
  const [typeFilter, setTypeFilter] = useState<'All' | TxType>('All')
  const [catFilter, setCatFilter] = useState('All')
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')

  const allCategories = useMemo(() => {
    const set = new Set([...expenseCategories, ...incomeCategories, ...transactions.map((t) => t.category)])
    return ['All', ...[...set].sort()]
  }, [expenseCategories, incomeCategories, transactions])

  const filtered = useMemo(() => {
    const q = query.trim().toLowerCase()
    return transactions.filter((t) => {
      if (typeFilter !== 'All' && t.type !== typeFilter) return false
      if (catFilter !== 'All' && t.category !== catFilter) return false
      if (startDate && t.date && t.date < startDate) return false
      if (endDate && t.date && t.date > endDate) return false
      if (
        q &&
        !(
          t.description.toLowerCase().includes(q) ||
          t.category.toLowerCase().includes(q) ||
          t.payment_method.toLowerCase().includes(q) ||
          t.notes.toLowerCase().includes(q)
        )
      ) {
        return false
      }
      return true
    })
  }, [transactions, query, typeFilter, catFilter, startDate, endDate])

  const totals = useMemo(() => {
    let inc = 0
    let exp = 0
    for (const t of filtered) {
      if (t.type === 'Income') inc += t.amount
      else exp += t.amount
    }
    return { inc, exp, net: inc - exp }
  }, [filtered])

  const hasFilters = Boolean(query || typeFilter !== 'All' || catFilter !== 'All' || startDate || endDate)

  const resetFilters = () => {
    setQuery('')
    setTypeFilter('All')
    setCatFilter('All')
    setStartDate('')
    setEndDate('')
  }

  return (
    <div className="animate-page space-y-5">
      <Header
        title="Transactions"
        subtitle="Search, filter, add, edit, and export every record"
        userName={userName}
        darkMode={darkMode}
        onToggleDarkMode={onToggleDarkMode}
        onOpenMobileMenu={onOpenMobileMenu}
        alerts={alerts}
        showSearch={false}
        onOpenProfile={() => onNavigate('settings')}
      />

      {/* Action bar */}
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2.5">
          <button
            onClick={() => onOpenAdd('Expense')}
            className="btn-primary flex cursor-pointer items-center gap-2 rounded-xl px-4 py-2.5 text-[13px] font-semibold"
          >
            <Plus className="h-4 w-4" />
            New Transaction
          </button>
          <a
            href={api.exportUrl}
            download="expenses.csv"
            className="btn-secondary flex items-center gap-2 rounded-xl px-4 py-2.5 text-[13px] font-semibold"
          >
            <Download className="h-4 w-4" />
            Export CSV
          </a>
        </div>
        {hasFilters && (
          <button
            onClick={resetFilters}
            className="btn-secondary flex cursor-pointer items-center gap-1.5 rounded-xl px-3.5 py-2 text-[12.5px] font-medium"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Reset filters
          </button>
        )}
      </div>

      {/* Filter card */}
      <div className="surface-card grid grid-cols-1 gap-3 p-4 md:grid-cols-12">
        <div className="relative md:col-span-4">
          <Search
            className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2"
            style={{ color: 'var(--text-muted)' }}
          />
          <input
            type="text"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search description, category, notes…"
            className="fx-input pl-9"
          />
        </div>
        <div className="md:col-span-2">
          <select
            value={typeFilter}
            onChange={(e) => setTypeFilter(e.target.value as 'All' | TxType)}
            className="fx-input cursor-pointer"
          >
            <option value="All">All Types</option>
            <option value="Expense">Expenses</option>
            <option value="Income">Income</option>
          </select>
        </div>
        <div className="md:col-span-2">
          <select
            value={catFilter}
            onChange={(e) => setCatFilter(e.target.value)}
            className="fx-input cursor-pointer"
          >
            {allCategories.map((c) => (
              <option key={c} value={c}>
                {c === 'All' ? 'All Categories' : c}
              </option>
            ))}
          </select>
        </div>
        <div className="md:col-span-2">
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            className="fx-input"
            title="Start date"
          />
        </div>
        <div className="md:col-span-2">
          <input
            type="date"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
            className="fx-input"
            title="End date"
          />
        </div>
      </div>

      {/* Summary strip */}
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
        <div className="surface-card px-4 py-3.5">
          <div className="text-[11.5px] font-medium" style={{ color: 'var(--text-secondary)' }}>
            Matching Records
          </div>
          <div className="tabular-nums mt-1 text-[20px] font-bold" style={{ color: 'var(--text)' }}>
            {filtered.length}
          </div>
        </div>
        <div className="surface-card px-4 py-3.5">
          <div className="text-[11.5px] font-medium" style={{ color: 'var(--text-secondary)' }}>
            Income
          </div>
          <div className="tabular-nums mt-1 text-[20px] font-bold" style={{ color: 'var(--success)' }}>
            {formatMoney(totals.inc, currency)}
          </div>
        </div>
        <div className="surface-card px-4 py-3.5">
          <div className="text-[11.5px] font-medium" style={{ color: 'var(--text-secondary)' }}>
            Expenses
          </div>
          <div className="tabular-nums mt-1 text-[20px] font-bold" style={{ color: 'var(--danger)' }}>
            {formatMoney(totals.exp, currency)}
          </div>
        </div>
        <div className="surface-card px-4 py-3.5">
          <div className="text-[11.5px] font-medium" style={{ color: 'var(--text-secondary)' }}>
            Net Cashflow
          </div>
          <div className="tabular-nums mt-1 text-[20px] font-bold" style={{ color: 'var(--text)' }}>
            {formatMoney(totals.net, currency, true)}
          </div>
        </div>
      </div>

      <TransactionTable
        transactions={filtered}
        currency={currency}
        onEdit={onEdit}
        onDelete={onDelete}
      />
    </div>
  )
}
