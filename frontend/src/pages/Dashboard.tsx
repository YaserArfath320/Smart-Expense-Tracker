import { useMemo, useState } from 'react'
import { ArrowRight, ArrowUpRight, Plus, ReceiptText, Wallet } from 'lucide-react'
import type { AlertItem, PageId, Transaction, TxType } from '../types'
import { computeSummary } from '../lib/format'
import { Header } from '../components/Header'
import { KpiCards } from '../components/KpiCards'
import { ExpenseDonutChart, IncomeExpenseChart, SpendingTrendChart } from '../components/Charts'
import { TransactionTable } from '../components/TransactionTable'

interface DashboardProps {
  transactions: Transaction[]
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

export function Dashboard({
  transactions,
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
}: DashboardProps) {
  const [search, setSearch] = useState('')
  const [granularity, setGranularity] = useState<'Weekly' | 'Monthly'>('Monthly')

  const summary = useMemo(() => computeSummary(transactions), [transactions])

  const recent = useMemo(() => {
    const q = search.trim().toLowerCase()
    if (!q) return transactions
    return transactions.filter(
      (t) =>
        t.description.toLowerCase().includes(q) ||
        t.category.toLowerCase().includes(q) ||
        t.payment_method.toLowerCase().includes(q) ||
        t.notes.toLowerCase().includes(q),
    )
  }, [transactions, search])

  return (
    <div className="animate-page space-y-5">
      <Header
        userName={userName}
        darkMode={darkMode}
        onToggleDarkMode={onToggleDarkMode}
        onOpenMobileMenu={onOpenMobileMenu}
        alerts={alerts}
        searchValue={search}
        onSearchChange={setSearch}
        showSearch
        onOpenProfile={() => onNavigate('settings')}
      />

      <KpiCards summary={summary} currency={currency} />

      {/* Quick Actions */}
      <div className="flex flex-wrap items-center gap-2.5">
        <button
          onClick={() => onOpenAdd('Expense')}
          className="btn-primary flex cursor-pointer items-center gap-2 rounded-xl px-4 py-2.5 text-[13px] font-semibold"
        >
          <Plus className="h-4 w-4" />
          Add Expense
        </button>
        <button
          onClick={() => onOpenAdd('Income')}
          className="btn-secondary flex cursor-pointer items-center gap-2 rounded-xl px-4 py-2.5 text-[13px] font-semibold"
        >
          <ArrowUpRight className="h-4 w-4" style={{ color: 'var(--success)' }} />
          Add Income
        </button>
        <button
          onClick={() => onNavigate('transactions')}
          className="btn-secondary flex cursor-pointer items-center gap-2 rounded-xl px-4 py-2.5 text-[13px] font-semibold"
        >
          <ReceiptText className="h-4 w-4" style={{ color: 'var(--text-secondary)' }} />
          View Transactions
        </button>
        <button
          onClick={() => onNavigate('budgets')}
          className="btn-secondary flex cursor-pointer items-center gap-2 rounded-xl px-4 py-2.5 text-[13px] font-semibold"
        >
          <Wallet className="h-4 w-4" style={{ color: 'var(--text-secondary)' }} />
          Set Budget
        </button>
      </div>

      {/* Analytics Grid */}
      <div className="grid grid-cols-1 gap-5 xl:grid-cols-12">
        <div className="surface-card p-5 xl:col-span-7">
          <div className="mb-4">
            <h2 className="text-[15px] font-semibold tracking-tight" style={{ color: 'var(--text)' }}>
              Income vs Expenses
            </h2>
            <p className="mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
              Monthly comparison of cash inflow and outflow
            </p>
          </div>
          <IncomeExpenseChart transactions={transactions} currency={currency} />
        </div>

        <div className="surface-card p-5 xl:col-span-5">
          <div className="mb-3">
            <h2 className="text-[15px] font-semibold tracking-tight" style={{ color: 'var(--text)' }}>
              Expense Breakdown
            </h2>
            <p className="mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
              Category-wise distribution of spending
            </p>
          </div>
          <ExpenseDonutChart transactions={transactions} currency={currency} />
        </div>
      </div>

      {/* Spending Trends */}
      <div className="surface-card p-5">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="text-[15px] font-semibold tracking-tight" style={{ color: 'var(--text)' }}>
              Spending Trends
            </h2>
            <p className="mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
              Monitor how your expenses change over time
            </p>
          </div>
          <div className="flex rounded-xl p-1" style={{ background: 'var(--surface-subtle)' }}>
            {(['Weekly', 'Monthly'] as const).map((opt) => {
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
        <SpendingTrendChart transactions={transactions} currency={currency} granularity={granularity} />
      </div>

      {/* Recent Transactions */}
      <div className="surface-card p-5">
        <div className="mb-4 flex items-center justify-between gap-3">
          <div>
            <h2 className="text-[15px] font-semibold tracking-tight" style={{ color: 'var(--text)' }}>
              Recent Transactions
            </h2>
            <p className="mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
              {search.trim()
                ? `Filtered by "${search.trim()}"`
                : 'Your latest recorded financial activity'}
            </p>
          </div>
          <button
            onClick={() => onNavigate('transactions')}
            className="flex cursor-pointer items-center gap-1 rounded-lg px-2.5 py-1.5 text-[12.5px] font-semibold transition-colors"
            style={{ color: 'var(--primary)' }}
            onMouseEnter={(e) => (e.currentTarget.style.background = 'var(--primary-soft)')}
            onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
          >
            View all
            <ArrowRight className="h-3.5 w-3.5" />
          </button>
        </div>
        <TransactionTable
          transactions={recent}
          currency={currency}
          limit={6}
          onEdit={onEdit}
          onDelete={onDelete}
        />
      </div>
    </div>
  )
}
