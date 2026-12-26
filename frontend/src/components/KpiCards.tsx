import { ArrowDownRight, ArrowUpRight, PiggyBank, TrendingDown, TrendingUp, Wallet } from 'lucide-react'
import { formatMoney } from '../lib/format'

interface SummaryData {
  refMonth: string
  totalBalance: number
  totalIncome: number
  totalExpenses: number
  monthlySavings: number
  balanceDelta: number | null
  incomeDelta: number | null
  expenseDelta: number | null
  savingsDelta: number | null
}

interface KpiCardsProps {
  summary: SummaryData
  currency: string
}

function DeltaBadge({ delta, invertGood = false }: { delta: number | null; invertGood?: boolean }) {
  if (delta === null) {
    return (
      <span
        className="inline-flex items-center rounded-full px-2 py-0.5 text-[11px] font-medium"
        style={{ background: 'var(--surface-subtle)', color: 'var(--text-muted)' }}
      >
        No prior data
      </span>
    )
  }
  const positive = delta >= 0
  const good = invertGood ? !positive : positive
  const Icon = positive ? ArrowUpRight : ArrowDownRight
  return (
    <span
      className="tabular-nums inline-flex items-center gap-0.5 rounded-full px-2 py-0.5 text-[11px] font-semibold"
      style={{
        background: good ? 'var(--success-soft)' : 'var(--danger-soft)',
        color: good ? 'var(--success)' : 'var(--danger)',
      }}
    >
      <Icon className="h-3 w-3" />
      {Math.abs(delta).toFixed(1)}%
    </span>
  )
}

export function KpiCards({ summary, currency }: KpiCardsProps) {
  const cards = [
    {
      label: 'Total Balance',
      value: summary.totalBalance,
      delta: summary.balanceDelta,
      invertGood: false,
      note: 'vs last month net',
      icon: Wallet,
      accent: 'var(--primary)',
      soft: 'var(--primary-soft)',
    },
    {
      label: 'Total Income',
      value: summary.totalIncome,
      delta: summary.incomeDelta,
      invertGood: false,
      note: 'vs last month',
      icon: TrendingUp,
      accent: 'var(--success)',
      soft: 'var(--success-soft)',
    },
    {
      label: 'Total Expenses',
      value: summary.totalExpenses,
      delta: summary.expenseDelta,
      invertGood: true,
      note: 'vs last month',
      icon: TrendingDown,
      accent: 'var(--danger)',
      soft: 'var(--danger-soft)',
    },
    {
      label: 'Monthly Savings',
      value: summary.monthlySavings,
      delta: summary.savingsDelta,
      invertGood: false,
      note: `for ${summary.refMonth}`,
      icon: PiggyBank,
      accent: 'var(--secondary)',
      soft: 'var(--secondary-soft)',
    },
  ]

  return (
    <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
      {cards.map((card) => {
        const Icon = card.icon
        return (
          <div
            key={card.label}
            className="surface-card surface-card-hover relative overflow-hidden p-5"
          >
            {/* Subtle top hairline accent */}
            <div
              className="absolute inset-x-0 top-0 h-[2.5px]"
              style={{ background: card.accent, opacity: 0.9 }}
            />
            <div className="mb-4 flex items-center justify-between">
              <span className="text-[13px] font-medium" style={{ color: 'var(--text-secondary)' }}>
                {card.label}
              </span>
              <span
                className="flex h-9 w-9 items-center justify-center rounded-xl"
                style={{ background: card.soft, color: card.accent }}
              >
                <Icon className="h-[18px] w-[18px]" />
              </span>
            </div>
            <div
              className="tabular-nums truncate text-[26px] font-bold tracking-[-0.03em] leading-none"
              style={{ color: 'var(--text)' }}
            >
              {formatMoney(card.value, currency)}
            </div>
            <div className="mt-3.5 flex items-center gap-2 text-[12px]" style={{ color: 'var(--text-muted)' }}>
              <DeltaBadge delta={card.delta} invertGood={card.invertGood} />
              <span className="truncate">{card.note}</span>
            </div>
          </div>
        )
      })}
    </section>
  )
}
