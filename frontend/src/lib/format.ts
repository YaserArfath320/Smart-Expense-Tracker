import {
  Briefcase,
  HeartPulse,
  Landmark,
  Laptop,
  Plane,
  Receipt,
  ShoppingBag,
  Sparkles,
  Tag,
  Utensils,
  type LucideIcon,
} from 'lucide-react'
import type { Transaction } from '../types'

export interface CategoryStyle {
  icon: LucideIcon
  color: string
  soft: string
}

const CATEGORY_STYLES: Record<string, CategoryStyle> = {
  Food: { icon: Utensils, color: '#F97316', soft: 'rgba(249, 115, 22, 0.11)' },
  Travel: { icon: Plane, color: '#0EA5E9', soft: 'rgba(14, 165, 233, 0.11)' },
  Shopping: { icon: ShoppingBag, color: '#8B5CF6', soft: 'rgba(139, 92, 246, 0.11)' },
  Bills: { icon: Receipt, color: '#635BFF', soft: 'rgba(99, 91, 255, 0.11)' },
  Health: { icon: HeartPulse, color: '#EC4899', soft: 'rgba(236, 72, 153, 0.11)' },
  Others: { icon: Tag, color: '#64748B', soft: 'rgba(100, 116, 139, 0.12)' },
  Salary: { icon: Briefcase, color: '#16A34A', soft: 'rgba(22, 163, 74, 0.11)' },
  Freelance: { icon: Laptop, color: '#10B981', soft: 'rgba(16, 185, 129, 0.11)' },
  Investments: { icon: Landmark, color: '#14B8A6', soft: 'rgba(20, 184, 166, 0.11)' },
  'Other Income': { icon: Sparkles, color: '#22C55E', soft: 'rgba(34, 197, 94, 0.11)' },
}

const FALLBACK_PALETTE = [
  { color: '#635BFF', soft: 'rgba(99, 91, 255, 0.11)' },
  { color: '#0EA5E9', soft: 'rgba(14, 165, 233, 0.11)' },
  { color: '#10B981', soft: 'rgba(16, 185, 129, 0.11)' },
  { color: '#F59E0B', soft: 'rgba(245, 158, 11, 0.11)' },
  { color: '#8B5CF6', soft: 'rgba(139, 92, 246, 0.11)' },
  { color: '#64748B', soft: 'rgba(100, 116, 139, 0.12)' },
]

export function getCategoryStyle(category: string): CategoryStyle {
  if (category in CATEGORY_STYLES) return CATEGORY_STYLES[category]
  const hash = [...category].reduce((acc, ch) => acc + ch.charCodeAt(0), 0)
  const palette = FALLBACK_PALETTE[hash % FALLBACK_PALETTE.length]
  return { icon: Tag, ...palette }
}

export function formatMoney(amount: number, symbol = '₹', signed = false): string {
  const abs = Math.abs(amount)
  const num = abs.toLocaleString('en-US', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  })
  if (signed) {
    if (amount > 0) return `+${symbol}${num}`
    if (amount < 0) return `-${symbol}${num}`
    return `${symbol}${num}`
  }
  return amount < 0 ? `-${symbol}${num}` : `${symbol}${num}`
}

export function formatCompact(amount: number, symbol = '₹'): string {
  const abs = Math.abs(amount)
  const sign = amount < 0 ? '-' : ''
  if (abs >= 1_000_000) return `${sign}${symbol}${(abs / 1_000_000).toFixed(1)}M`
  if (abs >= 1_000) return `${sign}${symbol}${(abs / 1_000).toFixed(abs >= 10_000 ? 0 : 1)}k`
  return `${sign}${symbol}${abs.toFixed(0)}`
}

export function formatDateShort(iso: string): string {
  if (!iso) return '—'
  const [y, m, d] = iso.split('-').map(Number)
  if (!y || !m || !d) return iso
  const dt = new Date(y, m - 1, d)
  return dt.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}

export function formatMonthLabel(ym: string): string {
  const [y, m] = ym.split('-').map(Number)
  if (!y || !m) return ym
  return new Date(y, m - 1, 1).toLocaleDateString('en-US', { month: 'short', year: 'numeric' })
}

export function getCurrentMonth(): string {
  const now = new Date()
  return `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}`
}

export function getPrevMonth(ym: string): string {
  const [y, m] = ym.split('-').map(Number)
  const dt = new Date(y, m - 2, 1)
  return `${dt.getFullYear()}-${String(dt.getMonth() + 1).padStart(2, '0')}`
}

export function getGreeting(name: string): string {
  const hour = new Date().getHours()
  const salutation = hour < 12 ? 'Good morning' : hour < 17 ? 'Good afternoon' : 'Good evening'
  return `${salutation}, ${name.trim() || 'there'}`
}

export function getInitials(name: string): string {
  const parts = name.trim().split(/\s+/).filter(Boolean)
  if (!parts.length) return 'SE'
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase()
  return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase()
}

export function getAvailableMonths(transactions: Transaction[]): string[] {
  const curr = getCurrentMonth()
  const set = new Set<string>([curr])
  for (const t of transactions) {
    if (t.date && t.date.length >= 7) set.add(t.date.slice(0, 7))
  }
  return [...set].sort().reverse()
}

export function computeSummary(transactions: Transaction[], refMonth = getCurrentMonth()) {
  const prevMonth = getPrevMonth(refMonth)
  let totalIncome = 0
  let totalExpenses = 0
  let currInc = 0
  let currExp = 0
  let prevInc = 0
  let prevExp = 0
  let hasPrev = false

  for (const t of transactions) {
    if (t.type === 'Income') totalIncome += t.amount
    else totalExpenses += t.amount

    const ym = t.date ? t.date.slice(0, 7) : ''
    if (ym === refMonth) {
      if (t.type === 'Income') currInc += t.amount
      else currExp += t.amount
    } else if (ym === prevMonth) {
      hasPrev = true
      if (t.type === 'Income') prevInc += t.amount
      else prevExp += t.amount
    }
  }

  const pct = (curr: number, prev: number) =>
    prev === 0 ? null : ((curr - prev) / Math.abs(prev)) * 100

  const currSav = currInc - currExp
  const prevSav = prevInc - prevExp

  return {
    refMonth,
    prevMonth,
    totalBalance: totalIncome - totalExpenses,
    totalIncome,
    totalExpenses,
    monthlySavings: currSav,
    monthlyIncome: currInc,
    monthlyExpenses: currExp,
    balanceDelta: hasPrev ? pct(currSav, prevSav) : null,
    incomeDelta: hasPrev ? pct(currInc, prevInc) : null,
    expenseDelta: hasPrev ? pct(currExp, prevExp) : null,
    savingsDelta: hasPrev ? pct(currSav, prevSav) : null,
  }
}

export function buildMonthlyCashflow(transactions: Transaction[]) {
  const map = new Map<string, { month: string; label: string; income: number; expense: number }>()
  for (const t of transactions) {
    if (!t.date || t.date.length < 7) continue
    const ym = t.date.slice(0, 7)
    const entry = map.get(ym) ?? {
      month: ym,
      label: formatMonthLabel(ym),
      income: 0,
      expense: 0,
    }
    if (t.type === 'Income') entry.income += t.amount
    else entry.expense += t.amount
    map.set(ym, entry)
  }
  return [...map.values()].sort((a, b) => a.month.localeCompare(b.month))
}

export function buildCategoryBreakdown(transactions: Transaction[], type: 'Expense' | 'Income' = 'Expense') {
  const map = new Map<string, { category: string; amount: number; count: number }>()
  let total = 0
  for (const t of transactions) {
    if (t.type !== type) continue
    const entry = map.get(t.category) ?? { category: t.category, amount: 0, count: 0 }
    entry.amount += t.amount
    entry.count += 1
    total += t.amount
    map.set(t.category, entry)
  }
  return [...map.values()]
    .sort((a, b) => b.amount - a.amount)
    .map((item) => ({
      ...item,
      share: total > 0 ? (item.amount / total) * 100 : 0,
      color: getCategoryStyle(item.category).color,
    }))
}

export function buildSpendingTrend(
  transactions: Transaction[],
  granularity: 'Daily' | 'Weekly' | 'Monthly',
) {
  const map = new Map<string, { key: string; label: string; amount: number }>()
  for (const t of transactions) {
    if (t.type !== 'Expense' || !t.date) continue
    const [y, m, d] = t.date.split('-').map(Number)
    if (!y || !m || !d) continue
    const dt = new Date(y, m - 1, d)
    let key = ''
    let label = ''
    if (granularity === 'Daily') {
      key = t.date
      label = dt.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
    } else if (granularity === 'Weekly') {
      const day = dt.getDay()
      const diff = dt.getDate() - day + (day === 0 ? -6 : 1)
      const monday = new Date(y, m - 1, diff)
      key = `${monday.getFullYear()}-${String(monday.getMonth() + 1).padStart(2, '0')}-${String(monday.getDate()).padStart(2, '0')}`
      label = monday.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
    } else {
      key = t.date.slice(0, 7)
      label = formatMonthLabel(key)
    }
    const entry = map.get(key) ?? { key, label, amount: 0 }
    entry.amount += t.amount
    map.set(key, entry)
  }
  return [...map.values()].sort((a, b) => a.key.localeCompare(b.key))
}
