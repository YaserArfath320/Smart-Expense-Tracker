# Smart Expense Tracker

A modern fintech-styled web application for tracking, filtering, analyzing, and budgeting personal expenses stored locally in `expenses.csv`.

Built with a **React + Vite + Tailwind CSS + Lucide + Recharts** frontend and a **FastAPI** backend reusing shared Python data helpers (`core/data.py`). The original Streamlit entry point (`expense.py`) is also included.

## Screenshots

### Dashboard (Dark Mode)
![Dashboard Dark Mode](docs/screenshots/dashboard-dark.png)

### Dashboard (Light Mode)
![Dashboard Light Mode](docs/screenshots/dashboard-light.png)

### Analytics
![Analytics](docs/screenshots/analytics-dark.png)

### Budgets
![Budgets](docs/screenshots/budgets-dark.png)

## Features

- **Dashboard** — Personalized greeting, live search, notification alerts popover, four KPI cards (**Total Balance**, **Total Income**, **Total Expenses**, **Monthly Savings**), quick actions, **Income vs Expenses** bar chart, **Expense Breakdown** donut chart, **Spending Trends** area chart, and recent transactions.
- **Transactions** — Search, filter by type/category/date range, summary strip, responsive ledger (desktop table & mobile cards), slide-over **Add / Edit / Delete** drawer, and CSV export.
- **Analytics** — Date-range filtering, summary metrics (average, highest expense, savings rate, top category), **Daily / Weekly / Monthly** spending trends, and category breakdown summary.
- **Budgets** — Monthly overall budget and optional per-category spending limits with progress bars and status alerts (<80%, ≥80% warning, over budget).
- **Categories** — Expense and income category cards with share indicators and custom category creation.
- **Settings** — Display name, currency selector (`₹`, `$`, `€`, `£`), Light / Dark mode with smooth circular transition, and CSV import/export (append or replace modes).

## Project Structure

```text
├── backend/main.py      # FastAPI REST API + SPA static serving
├── core/data.py         # CSV storage, settings persistence, and analytics
├── frontend/            # React + TypeScript + Vite + Tailwind + Recharts app
├── ui/                  # Streamlit UI modules (for legacy expense.py)
├── expense.py           # Legacy Streamlit app
└── requirements.txt     # Python dependencies
```

## Setup & Run

### 1. Backend & Python dependencies

```bash
python -m venv venv
venv\Scripts\activate  # On macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
```

### 2. Frontend build

```bash
cd frontend
npm install
npm run build
cd ..
```

### 3. Start the app

```bash
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` in your browser.

For frontend development with hot reload, run `npm run dev` inside `frontend/` alongside the FastAPI server (`http://localhost:5173`).

To run the legacy Streamlit interface instead:

```bash
streamlit run expense.py
```

## Data Storage

- Transactions are stored locally in `expenses.csv` (excluded from Git via `.gitignore`).
- Preferences (display name, currency, theme, budgets, custom categories) are stored locally in `settings.json` (also excluded via `.gitignore`).
- Legacy 4-column CSV files (`Date, Amount, Category, Description`) load automatically with safe defaults.
