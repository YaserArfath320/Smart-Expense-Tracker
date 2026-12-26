import type { AppSettings, AppState, TransactionPayload, TxType } from './types'

async function request<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(url, init)
  if (!res.ok) {
    let detail = `Request failed (${res.status})`
    try {
      const body = await res.json()
      if (body?.detail) detail = body.detail
    } catch {
      // ignore non-JSON error body
    }
    throw new Error(detail)
  }
  return res.json() as Promise<T>
}

export const api = {
  getState: () => request<AppState>('/api/state'),

  addTransaction: (payload: TransactionPayload) =>
    request<AppState>('/api/transactions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  updateTransaction: (id: number, payload: TransactionPayload) =>
    request<AppState>(`/api/transactions/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),

  deleteTransaction: (id: number) =>
    request<AppState>(`/api/transactions/${id}`, { method: 'DELETE' }),

  updateSettings: (patch: Partial<AppSettings>) =>
    request<AppState>('/api/settings', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(patch),
    }),

  addCategory: (name: string, type: TxType) =>
    request<AppState>('/api/categories', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, type }),
    }),

  importCsv: async (file: File, mode: 'append' | 'replace'): Promise<AppState> => {
    const form = new FormData()
    form.append('file', file)
    form.append('mode', mode)
    return request<AppState>('/api/import', { method: 'POST', body: form })
  },

  exportUrl: '/api/export',
}
