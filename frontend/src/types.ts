export type PageId =
  | 'dashboard'
  | 'transactions'
  | 'analytics'
  | 'budgets'
  | 'categories'
  | 'settings'

export type TxType = 'Expense' | 'Income'

export interface Transaction {
  id: number
  date: string // YYYY-MM-DD
  amount: number
  category: string
  description: string
  type: TxType
  payment_method: string
  notes: string
}

export interface TransactionPayload {
  date: string
  amount: number
  category: string
  description: string
  type: TxType
  payment_method: string
  notes: string
}

export interface AppSettings {
  user_name: string
  currency: string
  dark_mode: boolean
  monthly_budget: number
  category_budgets: Record<string, number>
  custom_expense_categories: string[]
  custom_income_categories: string[]
}

export interface AlertItem {
  level: 'danger' | 'warning' | 'success' | 'info'
  text: string
}

export interface AppState {
  transactions: Transaction[]
  settings: AppSettings
  expense_categories: string[]
  income_categories: string[]
  payment_methods: string[]
  alerts: AlertItem[]
  imported_count?: number
  skipped_count?: number
}

export interface ToastItem {
  id: number
  message: string
  tone: 'success' | 'error' | 'info'
}
