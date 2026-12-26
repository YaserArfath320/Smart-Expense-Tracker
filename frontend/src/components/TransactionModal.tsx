import { useEffect, useState } from 'react'
import { Check, Loader2, Trash2, X } from 'lucide-react'
import type { Transaction, TransactionPayload, TxType } from '../types'

interface TransactionModalProps {
  open: boolean
  initialType: TxType
  editing: Transaction | null
  expenseCategories: string[]
  incomeCategories: string[]
  paymentMethods: string[]
  currency: string
  onClose: () => void
  onSubmit: (payload: TransactionPayload, editId?: number) => Promise<void>
  onDelete?: (id: number) => Promise<void>
}

export function TransactionModal({
  open,
  initialType,
  editing,
  expenseCategories,
  incomeCategories,
  paymentMethods,
  currency,
  onClose,
  onSubmit,
  onDelete,
}: TransactionModalProps) {
  const today = new Date().toISOString().slice(0, 10)
  const [type, setType] = useState<TxType>(initialType)
  const [amount, setAmount] = useState('')
  const [description, setDescription] = useState('')
  const [category, setCategory] = useState('')
  const [date, setDate] = useState(today)
  const [method, setMethod] = useState(paymentMethods[0] ?? 'UPI')
  const [notes, setNotes] = useState('')
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    if (!open) return
    setError('')
    setSaving(false)
    if (editing) {
      setType(editing.type)
      setAmount(String(editing.amount))
      setDescription(editing.description)
      setCategory(editing.category)
      setDate(editing.date || today)
      setMethod(paymentMethods.includes(editing.payment_method) ? editing.payment_method : paymentMethods[0] ?? 'UPI')
      setNotes(editing.notes || '')
    } else {
      setType(initialType)
      setAmount('')
      setDescription('')
      const cats = initialType === 'Income' ? incomeCategories : expenseCategories
      setCategory(cats[0] ?? 'Others')
      setDate(today)
      setMethod(paymentMethods[0] ?? 'UPI')
      setNotes('')
    }
  }, [open, editing, initialType, expenseCategories, incomeCategories, paymentMethods, today])

  const catOptions = (() => {
    const base = type === 'Income' ? incomeCategories : expenseCategories
    return category && !base.includes(category) ? [...base, category] : base
  })()

  const handleTypeSwitch = (next: TxType) => {
    setType(next)
    const nextCats = next === 'Income' ? incomeCategories : expenseCategories
    if (!nextCats.includes(category)) {
      setCategory(nextCats[0] ?? 'Others')
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const num = Number(amount)
    if (!amount || Number.isNaN(num) || num <= 0) {
      setError('Please enter a valid amount greater than 0.')
      return
    }
    if (!date) {
      setError('Please select a date.')
      return
    }
    setError('')
    setSaving(true)
    try {
      await onSubmit(
        {
          type,
          amount: num,
          description: description.trim() || category,
          category,
          date,
          payment_method: method,
          notes: notes.trim(),
        },
        editing?.id,
      )
      onClose()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save transaction.')
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async () => {
    if (!editing || !onDelete) return
    setSaving(true)
    try {
      await onDelete(editing.id)
      onClose()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to delete transaction.')
    } finally {
      setSaving(false)
    }
  }

  if (!open) return null

  return (
    <div className="fixed inset-0 z-50 flex justify-end">
      <div
        className="animate-backdrop absolute inset-0 bg-black/35 backdrop-blur-[2px]"
        onClick={onClose}
      />
      <div
        className="animate-drawer relative flex h-full w-full max-w-[440px] flex-col border-l shadow-2xl"
        style={{
          background: 'var(--surface)',
          borderColor: 'var(--border)',
          boxShadow: 'var(--shadow-modal)',
        }}
      >
        {/* Drawer Header */}
        <div className="flex items-center justify-between border-b px-6 py-4.5" style={{ borderColor: 'var(--border)' }}>
          <div>
            <h2 className="text-[17px] font-bold tracking-tight" style={{ color: 'var(--text)' }}>
              {editing ? 'Edit Transaction' : 'New Transaction'}
            </h2>
            <p className="mt-0.5 text-[12.5px]" style={{ color: 'var(--text-secondary)' }}>
              {editing ? 'Update or delete this record.' : 'Log a new income or expense entry.'}
            </p>
          </div>
          <button
            onClick={onClose}
            className="flex h-8 w-8 cursor-pointer items-center justify-center rounded-lg transition-colors"
            style={{ color: 'var(--text-secondary)' }}
            onMouseEnter={(e) => (e.currentTarget.style.background = 'var(--surface-subtle)')}
            onMouseLeave={(e) => (e.currentTarget.style.background = 'transparent')}
            aria-label="Close drawer"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Form Body */}
        <form onSubmit={handleSubmit} className="flex flex-1 flex-col overflow-y-auto">
          <div className="flex-1 space-y-4.5 p-6">
            {/* Segmented Type Toggle */}
            <div
              className="grid grid-cols-2 gap-1 rounded-xl p-1"
              style={{ background: 'var(--surface-subtle)' }}
            >
              {(['Expense', 'Income'] as TxType[]).map((opt) => {
                const active = type === opt
                return (
                  <button
                    key={opt}
                    type="button"
                    onClick={() => handleTypeSwitch(opt)}
                    className="cursor-pointer rounded-lg py-2 text-[13px] font-semibold transition-all"
                    style={{
                      background: active ? 'var(--surface)' : 'transparent',
                      color: active
                        ? opt === 'Income'
                          ? 'var(--success)'
                          : 'var(--primary)'
                        : 'var(--text-secondary)',
                      boxShadow: active ? 'var(--shadow-card)' : 'none',
                    }}
                  >
                    {opt}
                  </button>
                )
              })}
            </div>

            {/* Amount */}
            <div>
              <label className="mb-1.5 block text-[12px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
                Amount ({currency})
              </label>
              <div className="relative">
                <span
                  className="pointer-events-none absolute left-3.5 top-1/2 -translate-y-1/2 text-[17px] font-semibold"
                  style={{ color: 'var(--text-muted)' }}
                >
                  {currency}
                </span>
                <input
                  type="number"
                  step="0.01"
                  min="0"
                  placeholder="0.00"
                  value={amount}
                  onChange={(e) => setAmount(e.target.value)}
                  className="fx-input tabular-nums pl-9 py-3 text-[20px] font-bold"
                  autoFocus
                />
              </div>
            </div>

            {/* Description */}
            <div>
              <label className="mb-1.5 block text-[12px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
                Description
              </label>
              <input
                type="text"
                placeholder="e.g., Monthly salary, Grocery run, Uber ride"
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                className="fx-input"
              />
            </div>

            {/* Category & Date */}
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="mb-1.5 block text-[12px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
                  Category
                </label>
                <select
                  value={category}
                  onChange={(e) => setCategory(e.target.value)}
                  className="fx-input cursor-pointer"
                >
                  {catOptions.map((c) => (
                    <option key={c} value={c}>
                      {c}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="mb-1.5 block text-[12px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
                  Date
                </label>
                <input
                  type="date"
                  value={date}
                  onChange={(e) => setDate(e.target.value)}
                  className="fx-input"
                />
              </div>
            </div>

            {/* Payment Method */}
            <div>
              <label className="mb-1.5 block text-[12px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
                Payment Method
              </label>
              <div className="flex flex-wrap gap-1.5">
                {paymentMethods.map((pm) => {
                  const active = method === pm
                  return (
                    <button
                      key={pm}
                      type="button"
                      onClick={() => setMethod(pm)}
                      className="cursor-pointer rounded-full border px-3 py-1.5 text-[12px] font-medium transition-all"
                      style={{
                        background: active ? 'var(--primary-soft)' : 'var(--surface)',
                        borderColor: active ? 'var(--primary-border)' : 'var(--border)',
                        color: active ? 'var(--primary)' : 'var(--text-secondary)',
                      }}
                    >
                      {pm}
                    </button>
                  )
                })}
              </div>
            </div>

            {/* Notes */}
            <div>
              <label className="mb-1.5 block text-[12px] font-semibold" style={{ color: 'var(--text-secondary)' }}>
                Notes <span style={{ color: 'var(--text-muted)', fontWeight: 400 }}>(optional)</span>
              </label>
              <textarea
                rows={3}
                placeholder="Add context, receipt reference, or memo…"
                value={notes}
                onChange={(e) => setNotes(e.target.value)}
                className="fx-input resize-none"
              />
            </div>

            {error && (
              <div
                className="rounded-xl border px-3.5 py-2.5 text-[12.5px] font-medium"
                style={{
                  background: 'var(--danger-soft)',
                  borderColor: 'transparent',
                  color: 'var(--danger)',
                }}
              >
                {error}
              </div>
            )}
          </div>

          {/* Drawer Footer */}
          <div className="flex items-center justify-between gap-2 border-t px-6 py-4" style={{ borderColor: 'var(--border)' }}>
            {editing && onDelete ? (
              <button
                type="button"
                disabled={saving}
                onClick={handleDelete}
                className="flex cursor-pointer items-center gap-1.5 rounded-xl px-3 py-2.5 text-[13px] font-semibold transition-colors"
                style={{ background: 'var(--danger-soft)', color: 'var(--danger)' }}
              >
                <Trash2 className="h-4 w-4" />
                Delete
              </button>
            ) : (
              <button
                type="button"
                onClick={onClose}
                className="btn-secondary cursor-pointer rounded-xl px-4 py-2.5 text-[13px] font-semibold"
              >
                Cancel
              </button>
            )}

            <button
              type="submit"
              disabled={saving}
              className="btn-primary flex cursor-pointer items-center gap-2 rounded-xl px-5 py-2.5 text-[13px] font-semibold disabled:opacity-60"
            >
              {saving ? <Loader2 className="h-4 w-4 animate-spin" /> : <Check className="h-4 w-4" />}
              {editing ? 'Save Changes' : `Add ${type}`}
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
