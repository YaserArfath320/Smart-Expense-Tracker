import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  Pie,
  PieChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { BarChart3, Calendar, PieChart as PieIcon } from 'lucide-react'
import type { Transaction } from '../types'
import {
  buildCategoryBreakdown,
  buildMonthlyCashflow,
  buildSpendingTrend,
  formatCompact,
  formatMoney,
} from '../lib/format'

function ChartEmpty({ icon: Icon, title, subtitle }: { icon: typeof BarChart3; title: string; subtitle: string }) {
  return (
    <div
      className="flex h-[240px] flex-col items-center justify-center rounded-xl border border-dashed px-4 text-center"
      style={{ borderColor: 'var(--border-strong)', background: 'var(--surface-subtle)' }}
    >
      <div
        className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl border"
        style={{ background: 'var(--surface)', borderColor: 'var(--border)', color: 'var(--text-muted)' }}
      >
        <Icon className="h-5 w-5" />
      </div>
      <p className="text-[13.5px] font-semibold" style={{ color: 'var(--text)' }}>
        {title}
      </p>
      <p className="mt-1 max-w-[260px] text-[12px]" style={{ color: 'var(--text-secondary)' }}>
        {subtitle}
      </p>
    </div>
  )
}

export function IncomeExpenseChart({
  transactions,
  currency,
}: {
  transactions: Transaction[]
  currency: string
}) {
  const data = buildMonthlyCashflow(transactions)
  if (!data.length) {
    return (
      <ChartEmpty
        icon={BarChart3}
        title="No cashflow data yet"
        subtitle="Add income and expense entries to compare monthly performance."
      />
    )
  }

  return (
    <div>
      <div className="mb-3 flex items-center gap-4 text-[12px] font-medium" style={{ color: 'var(--text-secondary)' }}>
        <span className="inline-flex items-center gap-1.5">
          <span className="h-2.5 w-2.5 rounded-full" style={{ background: 'var(--success)' }} />
          Income
        </span>
        <span className="inline-flex items-center gap-1.5">
          <span className="h-2.5 w-2.5 rounded-full" style={{ background: 'var(--primary)' }} />
          Expenses
        </span>
      </div>
      <div className="h-[250px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data} barGap={6} margin={{ top: 6, right: 6, left: -12, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="var(--grid)" />
            <XAxis
              dataKey="label"
              axisLine={false}
              tickLine={false}
              tick={{ fill: 'var(--text-secondary)', fontSize: 11.5 }}
            />
            <YAxis
              axisLine={false}
              tickLine={false}
              tickFormatter={(v) => formatCompact(Number(v), currency)}
              tick={{ fill: 'var(--text-muted)', fontSize: 11 }}
            />
            <Tooltip
              cursor={{ fill: 'var(--surface-subtle)', opacity: 0.7 }}
              contentStyle={{
                background: 'var(--surface)',
                border: '1px solid var(--border)',
                borderRadius: 12,
                boxShadow: 'var(--shadow-hover)',
                fontSize: 12.5,
              }}
              labelStyle={{ color: 'var(--text)', fontWeight: 600, marginBottom: 4 }}
              formatter={(value: unknown, name: unknown) => [
                formatMoney(Number(value), currency),
                String(name) === 'income' ? 'Income' : 'Expenses',
              ]}
            />
            <Bar dataKey="income" name="income" fill="var(--success)" radius={[6, 6, 0, 0]} maxBarSize={32} />
            <Bar dataKey="expense" name="expense" fill="var(--primary)" radius={[6, 6, 0, 0]} maxBarSize={32} />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  )
}

export function ExpenseDonutChart({
  transactions,
  currency,
}: {
  transactions: Transaction[]
  currency: string
}) {
  const data = buildCategoryBreakdown(transactions, 'Expense')
  const total = data.reduce((s, d) => s + d.amount, 0)

  if (!data.length) {
    return (
      <ChartEmpty
        icon={PieIcon}
        title="No expenses recorded"
        subtitle="Record an expense to see your category breakdown."
      />
    )
  }

  return (
    <div className="flex flex-col gap-3">
      <div className="relative h-[205px] w-full">
        <ResponsiveContainer width="100%" height="100%">
          <PieChart>
            <Pie
              data={data}
              dataKey="amount"
              nameKey="category"
              cx="50%"
              cy="50%"
              innerRadius={62}
              outerRadius={90}
              paddingAngle={2.5}
              stroke="var(--surface)"
              strokeWidth={2}
            >
              {data.map((entry) => (
                <Cell key={entry.category} fill={entry.color} />
              ))}
            </Pie>
            <Tooltip
              contentStyle={{
                background: 'var(--surface)',
                border: '1px solid var(--border)',
                borderRadius: 12,
                boxShadow: 'var(--shadow-hover)',
                fontSize: 12.5,
              }}
              formatter={(value: unknown, name: unknown) => [
                formatMoney(Number(value), currency),
                String(name),
              ]}
            />
          </PieChart>
        </ResponsiveContainer>
        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center">
          <span className="text-[10px] font-semibold uppercase tracking-[0.06em]" style={{ color: 'var(--text-muted)' }}>
            Total Spent
          </span>
          <span className="tabular-nums mt-0.5 text-[15px] font-bold" style={{ color: 'var(--text)' }}>
            {formatCompact(total, currency)}
          </span>
        </div>
      </div>

      <div className="space-y-1.5">
        {data.slice(0, 6).map((item) => (
          <div
            key={item.category}
            className="flex items-center justify-between rounded-lg px-2 py-1 text-[12.5px] transition-colors"
            onMouseEnter={(e) => (e.currentTarget.style.background = 'var(--surface-subtle)')}
            onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
          >
            <span className="flex items-center gap-2 font-medium" style={{ color: 'var(--text)' }}>
              <span className="h-2.5 w-2.5 rounded-[3px]" style={{ background: item.color }} />
              {item.category}
            </span>
            <span className="tabular-nums flex items-center gap-2.5">
              <span className="font-semibold" style={{ color: 'var(--text)' }}>
                {formatMoney(item.amount, currency)}
              </span>
              <span className="w-10 text-right text-[11.5px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
                {item.share.toFixed(0)}%
              </span>
            </span>
          </div>
        ))}
      </div>
    </div>
  )
}

export function SpendingTrendChart({
  transactions,
  currency,
  granularity,
}: {
  transactions: Transaction[]
  currency: string
  granularity: 'Daily' | 'Weekly' | 'Monthly'
}) {
  const data = buildSpendingTrend(transactions, granularity)
  if (!data.length) {
    return (
      <ChartEmpty
        icon={Calendar}
        title="No spending trend yet"
        subtitle="Log expenses across dates to visualize spending momentum."
      />
    )
  }

  return (
    <div className="h-[235px] w-full">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={data} margin={{ top: 8, right: 12, left: -12, bottom: 0 }}>
          <defs>
            <linearGradient id="trendGrad" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0%" stopColor="#635BFF" stopOpacity={0.22} />
              <stop offset="100%" stopColor="#635BFF" stopOpacity={0.0} />
            </linearGradient>
          </defs>
          <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="var(--grid)" />
          <XAxis
            dataKey="label"
            axisLine={false}
            tickLine={false}
            tick={{ fill: 'var(--text-secondary)', fontSize: 11.5 }}
          />
          <YAxis
            axisLine={false}
            tickLine={false}
            tickFormatter={(v) => formatCompact(Number(v), currency)}
            tick={{ fill: 'var(--text-muted)', fontSize: 11 }}
          />
          <Tooltip
            contentStyle={{
              background: 'var(--surface)',
              border: '1px solid var(--border)',
              borderRadius: 12,
              boxShadow: 'var(--shadow-hover)',
              fontSize: 12.5,
            }}
            labelStyle={{ color: 'var(--text)', fontWeight: 600, marginBottom: 4 }}
            formatter={(value: unknown) => [formatMoney(Number(value), currency), 'Expenses']}
          />
          <Area
            type="monotone"
            dataKey="amount"
            stroke="var(--primary)"
            strokeWidth={2.5}
            fill="url(#trendGrad)"
            dot={{ r: 4, fill: 'var(--primary)', stroke: 'var(--surface)', strokeWidth: 2 }}
            activeDot={{ r: 6, fill: 'var(--primary)', stroke: 'var(--surface)', strokeWidth: 2 }}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  )
}
