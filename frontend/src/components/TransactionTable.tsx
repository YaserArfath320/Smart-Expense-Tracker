import { Inbox, Pencil, Trash2 } from 'lucide-react'
import type { Transaction } from '../types'
import { formatDateShort, formatMoney, getCategoryStyle } from '../lib/format'

interface TransactionTableProps {
  transactions: Transaction[]
  currency: string
  limit?: number
  onEdit?: (tx: Transaction) => void
  onDelete?: (tx: Transaction) => void
  emptyTitle?: string
  emptySubtitle?: string
}

export function TransactionTable({
  transactions,
  currency,
  limit,
  onEdit,
  onDelete,
  emptyTitle = 'No transactions found',
  emptySubtitle = 'Add your first expense or income, or try adjusting your search and filters.',
}: TransactionTableProps) {
  const rows = limit ? transactions.slice(0, limit) : transactions

  if (!rows.length) {
    return (
      <div
        className="flex flex-col items-center justify-center rounded-2xl border border-dashed px-6 py-12 text-center"
        style={{ borderColor: 'var(--border-strong)', background: 'var(--surface-subtle)' }}
      >
        <div
          className="mb-3 flex h-12 w-12 items-center justify-center rounded-2xl border shadow-xs"
          style={{ background: 'var(--surface)', borderColor: 'var(--border)', color: 'var(--text-muted)' }}
        >
          <Inbox className="h-5 w-5" />
        </div>
        <p className="text-[14px] font-semibold" style={{ color: 'var(--text)' }}>
          {emptyTitle}
        </p>
        <p className="mt-1 max-w-xs text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
          {emptySubtitle}
        </p>
      </div>
    )
  }

  return (
    <div
      className="overflow-hidden rounded-2xl border"
      style={{ borderColor: 'var(--border)', background: 'var(--surface)' }}
    >
      {/* Desktop Table */}
      <div className="hidden md:block overflow-x-auto">
        <table className="w-full border-collapse text-left">
          <thead>
            <tr
              className="border-b text-[11px] font-semibold uppercase tracking-[0.06em]"
              style={{
                background: 'var(--surface-subtle)',
                borderColor: 'var(--border)',
                color: 'var(--text-secondary)',
              }}
            >
              <th className="px-5 py-3">Transaction</th>
              <th className="px-4 py-3">Category</th>
              <th className="px-4 py-3">Date</th>
              <th className="px-4 py-3">Payment</th>
              <th className="px-5 py-3 text-right">Amount</th>
              {(onEdit || onDelete) && <th className="w-24 px-4 py-3 text-right">Actions</th>}
            </tr>
          </thead>
          <tbody>
            {rows.map((tx) => {
              const style = getCategoryStyle(tx.category)
              const Icon = style.icon
              const isIncome = tx.type === 'Income'
              return (
                <tr
                  key={tx.id}
                  className="group border-b last:border-b-0 transition-colors"
                  style={{ borderColor: 'var(--border)' }}
                  onMouseEnter={(e) => (e.currentTarget.style.background = 'var(--surface-hover)')}
                  onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
                >
                  <td className="px-5 py-3.5">
                    <div className="flex items-center gap-3 min-w-0">
                      <span
                        className="flex h-9 w-9 shrink-0 items-center justify-center rounded-xl"
                        style={{ background: style.soft, color: style.color }}
                      >
                        <Icon className="h-[17px] w-[17px]" />
                      </span>
                      <div className="min-w-0">
                        <div className="truncate text-[13.5px] font-semibold" style={{ color: 'var(--text)' }}>
                          {tx.description}
                        </div>
                        {tx.notes && (
                          <div className="truncate text-[11.5px]" style={{ color: 'var(--text-muted)' }}>
                            {tx.notes}
                          </div>
                        )}
                      </div>
                    </div>
                  </td>
                  <td className="px-4 py-3.5">
                    <span
                      className="inline-flex items-center gap-1.5 rounded-full px-2.5 py-1 text-[11.5px] font-semibold"
                      style={{ background: style.soft, color: style.color }}
                    >
                      <span className="h-1.5 w-1.5 rounded-full" style={{ background: style.color }} />
                      {tx.category}
                    </span>
                  </td>
                  <td className="tabular-nums px-4 py-3.5 text-[13px]" style={{ color: 'var(--text-secondary)' }}>
                    {formatDateShort(tx.date)}
                  </td>
                  <td className="px-4 py-3.5 text-[13px]" style={{ color: 'var(--text-secondary)' }}>
                    {tx.payment_method || '—'}
                  </td>
                  <td className="px-5 py-3.5 text-right">
                    <div
                      className="tabular-nums text-[13.5px] font-bold"
                      style={{ color: isIncome ? 'var(--success)' : 'var(--text)' }}
                    >
                      {formatMoney(isIncome ? tx.amount : -tx.amount, currency, true)}
                    </div>
                    <div
                      className="text-[10.5px] font-semibold uppercase tracking-[0.04em]"
                      style={{ color: isIncome ? 'var(--success)' : 'var(--text-muted)' }}
                    >
                      {tx.type}
                    </div>
                  </td>
                  {(onEdit || onDelete) && (
                    <td className="px-4 py-3.5 text-right">
                      <div className="flex items-center justify-end gap-1 opacity-75 group-hover:opacity-100 transition-opacity">
                        {onEdit && (
                          <button
                            onClick={() => onEdit(tx)}
                            className="flex h-8 w-8 cursor-pointer items-center justify-center rounded-lg transition-colors"
                            style={{ color: 'var(--text-secondary)' }}
                            onMouseEnter={(e) => {
                              e.currentTarget.style.background = 'var(--primary-soft)'
                              e.currentTarget.style.color = 'var(--primary)'
                            }}
                            onMouseLeave={(e) => {
                              e.currentTarget.style.background = 'transparent'
                              e.currentTarget.style.color = 'var(--text-secondary)'
                            }}
                            title="Edit"
                          >
                            <Pencil className="h-3.5 w-3.5" />
                          </button>
                        )}
                        {onDelete && (
                          <button
                            onClick={() => onDelete(tx)}
                            className="flex h-8 w-8 cursor-pointer items-center justify-center rounded-lg transition-colors"
                            style={{ color: 'var(--text-secondary)' }}
                            onMouseEnter={(e) => {
                              e.currentTarget.style.background = 'var(--danger-soft)'
                              e.currentTarget.style.color = 'var(--danger)'
                            }}
                            onMouseLeave={(e) => {
                              e.currentTarget.style.background = 'transparent'
                              e.currentTarget.style.color = 'var(--text-secondary)'
                            }}
                            title="Delete"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                          </button>
                        )}
                      </div>
                    </td>
                  )}
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>

      {/* Mobile Cards */}
      <div className="divide-y md:hidden" style={{ borderColor: 'var(--border)' }}>
        {rows.map((tx) => {
          const style = getCategoryStyle(tx.category)
          const Icon = style.icon
          const isIncome = tx.type === 'Income'
          return (
            <div key={tx.id} className="p-4" style={{ borderColor: 'var(--border)' }}>
              <div className="flex items-start justify-between gap-3">
                <div className="flex items-center gap-3 min-w-0">
                  <span
                    className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl"
                    style={{ background: style.soft, color: style.color }}
                  >
                    <Icon className="h-[18px] w-[18px]" />
                  </span>
                  <div className="min-w-0">
                    <div className="truncate text-[13.5px] font-semibold" style={{ color: 'var(--text)' }}>
                      {tx.description}
                    </div>
                    <div className="mt-0.5 flex items-center gap-2 text-[11.5px]" style={{ color: 'var(--text-muted)' }}>
                      <span style={{ color: style.color, fontWeight: 600 }}>{tx.category}</span>
                      <span>•</span>
                      <span>{formatDateShort(tx.date)}</span>
                    </div>
                  </div>
                </div>
                <div className="text-right shrink-0">
                  <div
                    className="tabular-nums text-[13.5px] font-bold"
                    style={{ color: isIncome ? 'var(--success)' : 'var(--text)' }}
                  >
                    {formatMoney(isIncome ? tx.amount : -tx.amount, currency, true)}
                  </div>
                  <div className="text-[10.5px]" style={{ color: 'var(--text-muted)' }}>
                    {tx.payment_method || tx.type}
                  </div>
                </div>
              </div>
              {(onEdit || onDelete) && (
                <div className="mt-3 flex justify-end gap-2">
                  {onEdit && (
                    <button
                      onClick={() => onEdit(tx)}
                      className="btn-secondary flex items-center gap-1 rounded-lg px-2.5 py-1 text-[12px] font-medium"
                    >
                      <Pencil className="h-3 w-3" /> Edit
                    </button>
                  )}
                  {onDelete && (
                    <button
                      onClick={() => onDelete(tx)}
                      className="flex items-center gap-1 rounded-lg border px-2.5 py-1 text-[12px] font-medium"
                      style={{
                        background: 'var(--danger-soft)',
                        color: 'var(--danger)',
                        borderColor: 'transparent',
                      }}
                    >
                      <Trash2 className="h-3 w-3" /> Delete
                    </button>
                  )}
                </div>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}
