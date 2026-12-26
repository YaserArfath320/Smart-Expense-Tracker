# Smart Expense Tracker

A Streamlit web application for tracking, filtering, analyzing, and budgeting personal expenses stored in a local CSV file (`expenses.csv`).

## Features

- **Add Expense** — Log expenses with date, amount, category (`Food`, `Travel`, `Shopping`, `Bills`, `Health`, `Others`), and description.
- **Update/Delete** — Select any existing row to edit or remove it.
- **Filter Data** — Filter expenses by date range and category.
- **Insight** — View summary metrics (total, average, highest expense, top category), spending-by-category chart, spending-over-time trend chart, and category breakdown table.
- **Budget Tracker** — Set a monthly budget, pick a month, track progress with alerts (under budget, ≥80% warning, over budget), and review that month's expenses.
- **Upload/Download** — Export expenses to CSV or import a CSV (`Date, Amount, Category, Description`) by appending or replacing existing data.

## Setup & Run

```bash
python -m venv venv
venv\Scripts\activate  # On macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
streamlit run expense.py
```

The app runs locally at `http://localhost:8501`.

## Data Storage

Expenses are saved locally to `expenses.csv` (excluded from Git via `.gitignore`). If the file does not exist yet, the app starts with an empty table and creates it when you add or import expenses.
