"""Backward-compatible CSV data storage, settings persistence, and analytics."""

from __future__ import annotations

import json
import os
from datetime import date
from typing import Any

import pandas as pd

FILE_NAME = "expenses.csv"
SETTINGS_FILE = "settings.json"

DEFAULT_EXPENSE_CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Health", "Others"]
DEFAULT_INCOME_CATEGORIES = ["Salary", "Freelance", "Investments", "Other Income"]
PAYMENT_METHODS = ["UPI", "Card", "Cash", "Bank Transfer", "Net Banking", "Wallet"]
REQUIRED_COLUMNS = ["Date", "Amount", "Category", "Description"]
ALL_COLUMNS = ["Date", "Amount", "Category", "Description", "Type", "Payment Method", "Notes"]

CURRENCY_OPTIONS = {
    "INR (₹)": "₹",
    "USD ($)": "$",
    "EUR (€)": "€",
    "GBP (£)": "£",
}

DEFAULT_SETTINGS: dict[str, Any] = {
    "user_name": "Yaser",
    "currency": "₹",
    "dark_mode": False,
    "monthly_budget": 0.0,
    "category_budgets": {},
    "custom_expense_categories": [],
    "custom_income_categories": [],
}


def load_settings() -> dict[str, Any]:
    """Load persisted UI settings with safe defaults."""
    settings = dict(DEFAULT_SETTINGS)
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as fh:
                stored = json.load(fh)
            if isinstance(stored, dict):
                settings.update(stored)
        except Exception:
            pass
    return settings


def save_settings(settings: dict[str, Any]) -> None:
    """Persist UI settings to local JSON file."""
    with open(SETTINGS_FILE, "w", encoding="utf-8") as fh:
        json.dump(settings, fh, indent=2)


def get_expense_categories(settings: dict[str, Any]) -> list[str]:
    """Return ordered expense categories including any user-added ones."""
    extras = [c for c in settings.get("custom_expense_categories", []) if c not in DEFAULT_EXPENSE_CATEGORIES]
    return DEFAULT_EXPENSE_CATEGORIES + extras


def get_income_categories(settings: dict[str, Any]) -> list[str]:
    """Return ordered income categories including any user-added ones."""
    extras = [c for c in settings.get("custom_income_categories", []) if c not in DEFAULT_INCOME_CATEGORIES]
    return DEFAULT_INCOME_CATEGORIES + extras


def normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Ensure all schema columns exist with clean dtypes (legacy CSV safe)."""
    out = df.copy()
    for col in REQUIRED_COLUMNS:
        if col not in out.columns:
            out[col] = "" if col != "Amount" else 0.0

    if "Type" not in out.columns:
        out["Type"] = "Expense"
    else:
        out["Type"] = out["Type"].fillna("Expense").astype(str).str.strip()
        out.loc[~out["Type"].isin(["Expense", "Income"]), "Type"] = "Expense"

    if "Payment Method" not in out.columns:
        out["Payment Method"] = "—"
    else:
        out["Payment Method"] = out["Payment Method"].fillna("—").astype(str).str.strip()
        out.loc[out["Payment Method"] == "", "Payment Method"] = "—"

    if "Notes" not in out.columns:
        out["Notes"] = ""
    else:
        out["Notes"] = out["Notes"].fillna("").astype(str)

    out["Date"] = pd.to_datetime(out["Date"], errors="coerce")
    out["Amount"] = pd.to_numeric(out["Amount"], errors="coerce").fillna(0.0)
    out["Category"] = out["Category"].fillna("Others").astype(str).str.strip()
    out["Description"] = out["Description"].fillna("").astype(str).str.strip()
    return out[ALL_COLUMNS]


def load_data() -> pd.DataFrame:
    """Load transactions from expenses.csv; returns empty frame if missing."""
    if not os.path.exists(FILE_NAME):
        return normalize_dataframe(pd.DataFrame(columns=ALL_COLUMNS))
    df = pd.read_csv(FILE_NAME)
    return normalize_dataframe(df)


def save_data(df: pd.DataFrame) -> None:
    """Save transactions cleanly to expenses.csv."""
    out = normalize_dataframe(df)
    out["Date"] = out["Date"].dt.strftime("%Y-%m-%d")
    out.to_csv(FILE_NAME, index=False)


def format_currency(amount: float, symbol: str = "₹", signed: bool = False) -> str:
    """Format monetary values cleanly with optional explicit sign."""
    abs_val = abs(float(amount))
    formatted = f"{symbol}{abs_val:,.2f}"
    if signed:
        if amount > 0:
            return f"+{formatted}"
        if amount < 0:
            return f"-{formatted}"
    elif amount < 0:
        return f"-{formatted}"
    return formatted


def available_months(df: pd.DataFrame) -> list[str]:
    """Return sorted YYYY-MM months including the current month."""
    current = date.today().strftime("%Y-%m")
    dated = df.dropna(subset=["Date"])
    months = (
        sorted(dated["Date"].dt.to_period("M").astype(str).unique().tolist(), reverse=True)
        if not dated.empty
        else []
    )
    if current not in months:
        months.insert(0, current)
    return months


def _pct_change(current: float, previous: float) -> float | None:
    if previous == 0:
        return None
    return ((current - previous) / abs(previous)) * 100.0


def compute_summary(df: pd.DataFrame, ref_month: str | None = None) -> dict[str, Any]:
    """Compute top-level KPI totals and honest month-over-month deltas."""
    if ref_month is None:
        ref_month = date.today().strftime("%Y-%m")

    prev_period = pd.Period(ref_month, freq="M") - 1
    prev_month = str(prev_period)

    total_income = float(df.loc[df["Type"] == "Income", "Amount"].sum())
    total_expenses = float(df.loc[df["Type"] == "Expense", "Amount"].sum())
    total_balance = total_income - total_expenses

    dated = df.dropna(subset=["Date"]).copy()
    if not dated.empty:
        dated["Month"] = dated["Date"].dt.to_period("M").astype(str)
        curr_df = dated[dated["Month"] == ref_month]
        prev_df = dated[dated["Month"] == prev_month]
    else:
        curr_df = df.iloc[0:0]
        prev_df = df.iloc[0:0]

    curr_inc = float(curr_df.loc[curr_df["Type"] == "Income", "Amount"].sum())
    curr_exp = float(curr_df.loc[curr_df["Type"] == "Expense", "Amount"].sum())
    curr_sav = curr_inc - curr_exp

    prev_inc = float(prev_df.loc[prev_df["Type"] == "Income", "Amount"].sum())
    prev_exp = float(prev_df.loc[prev_df["Type"] == "Expense", "Amount"].sum())
    prev_sav = prev_inc - prev_exp

    return {
        "ref_month": ref_month,
        "prev_month": prev_month,
        "total_balance": total_balance,
        "total_income": total_income,
        "total_expenses": total_expenses,
        "monthly_savings": curr_sav,
        "monthly_income": curr_inc,
        "monthly_expenses": curr_exp,
        "income_delta": _pct_change(curr_inc, prev_inc),
        "expense_delta": _pct_change(curr_exp, prev_exp),
        "savings_delta": _pct_change(curr_sav, prev_sav),
        "balance_delta": _pct_change(curr_sav, prev_sav),
        "tx_count": len(df),
        "has_prev_data": not prev_df.empty,
    }


def monthly_cashflow(df: pd.DataFrame) -> pd.DataFrame:
    """Return monthly Income vs Expense summary sorted chronologically."""
    dated = df.dropna(subset=["Date"]).copy()
    if dated.empty:
        return pd.DataFrame(columns=["Month", "Type", "Amount"])
    dated["Month"] = dated["Date"].dt.to_period("M").astype(str)
    grouped = dated.groupby(["Month", "Type"], as_index=False)["Amount"].sum()

    # Ensure both Income and Expense rows exist for every month present
    months = sorted(dated["Month"].unique().tolist())
    full_idx = pd.MultiIndex.from_product([months, ["Income", "Expense"]], names=["Month", "Type"])
    grouped = (
        grouped.set_index(["Month", "Type"])
        .reindex(full_idx, fill_value=0.0)
        .reset_index()
    )
    return grouped.sort_values("Month")


def category_breakdown(df: pd.DataFrame, tx_type: str = "Expense") -> pd.DataFrame:
    """Return category totals, counts, and percentage share."""
    subset = df[df["Type"] == tx_type]
    if subset.empty:
        return pd.DataFrame(columns=["Category", "Amount", "Count", "Share"])
    grouped = (
        subset.groupby("Category", as_index=False)
        .agg(Amount=("Amount", "sum"), Count=("Amount", "count"))
        .sort_values("Amount", ascending=False)
    )
    total = float(grouped["Amount"].sum())
    grouped["Share"] = (grouped["Amount"] / total * 100.0) if total > 0 else 0.0
    return grouped


def spending_trend(df: pd.DataFrame, granularity: str = "Monthly") -> pd.DataFrame:
    """Return expense trend aggregated by Daily, Weekly, or Monthly."""
    expenses = df[(df["Type"] == "Expense")].dropna(subset=["Date"]).copy()
    if expenses.empty:
        return pd.DataFrame(columns=["Period", "Amount", "SortKey"])

    if granularity == "Daily":
        expenses["SortKey"] = expenses["Date"].dt.normalize()
        expenses["Period"] = expenses["Date"].dt.strftime("%b %d")
    elif granularity == "Weekly":
        expenses["SortKey"] = expenses["Date"].dt.to_period("W").apply(lambda p: p.start_time)
        expenses["Period"] = expenses["SortKey"].dt.strftime("%b %d")
    else:
        expenses["SortKey"] = expenses["Date"].dt.to_period("M").apply(lambda p: p.start_time)
        expenses["Period"] = expenses["SortKey"].dt.strftime("%b %Y")

    grouped = (
        expenses.groupby(["SortKey", "Period"], as_index=False)["Amount"]
        .sum()
        .sort_values("SortKey")
    )
    return grouped


def filter_transactions(
    df: pd.DataFrame,
    query: str = "",
    tx_type: str = "All",
    categories: list[str] | None = None,
    start_date: date | None = None,
    end_date: date | None = None,
) -> pd.DataFrame:
    """Filter transactions safely by search query, type, categories, and date range."""
    out = df.copy()
    if tx_type in ("Expense", "Income"):
        out = out[out["Type"] == tx_type]
    if categories is not None:
        out = out[out["Category"].isin(categories)]
    if start_date is not None:
        out = out[out["Date"].isna() | (out["Date"] >= pd.to_datetime(start_date))]
    if end_date is not None:
        out = out[out["Date"].isna() | (out["Date"] <= pd.to_datetime(end_date))]
    if query and query.strip():
        q = query.strip().lower()
        mask = (
            out["Description"].str.lower().str.contains(q, na=False)
            | out["Category"].str.lower().str.contains(q, na=False)
            | out["Payment Method"].str.lower().str.contains(q, na=False)
            | out["Notes"].str.lower().str.contains(q, na=False)
        )
        out = out[mask]
    return out.sort_values("Date", ascending=False, na_position="last")


def build_alerts(df: pd.DataFrame, settings: dict[str, Any]) -> list[dict[str, str]]:
    """Build real notifications based on current budget and transaction state."""
    alerts: list[dict[str, str]] = []
    symbol = settings.get("currency", "₹")
    budget = float(settings.get("monthly_budget", 0.0))
    summary = compute_summary(df)
    spent = summary["monthly_expenses"]

    if budget > 0:
        pct = (spent / budget) * 100.0
        if spent > budget:
            alerts.append({
                "level": "danger",
                "text": f"Monthly budget exceeded by {format_currency(spent - budget, symbol)} ({pct:.0f}% used).",
            })
        elif pct >= 80:
            alerts.append({
                "level": "warning",
                "text": f"You've used {pct:.0f}% of your {format_currency(budget, symbol)} monthly budget.",
            })
        else:
            alerts.append({
                "level": "success",
                "text": f"On track: {format_currency(budget - spent, symbol)} remaining this month.",
            })
    else:
        alerts.append({
            "level": "info",
            "text": "Set a monthly budget in Budgets to get spending alerts.",
        })

    if df.empty:
        alerts.append({
            "level": "info",
            "text": "No transactions yet. Click Add Expense or Import CSV to get started.",
        })
    elif summary["total_income"] == 0:
        alerts.append({
            "level": "info",
            "text": "Add an income entry to unlock accurate balance and savings tracking.",
        })

    return alerts
