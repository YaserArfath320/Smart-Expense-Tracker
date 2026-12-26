"""FastAPI REST API reusing core.data (expenses.csv & settings.json)."""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any, Literal

import pandas as pd
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from core.data import (
    ALL_COLUMNS,
    PAYMENT_METHODS,
    REQUIRED_COLUMNS,
    build_alerts,
    get_expense_categories,
    get_income_categories,
    load_data,
    load_settings,
    normalize_dataframe,
    save_data,
    save_settings,
)

app = FastAPI(title="Smart Expense Tracker API", version="2.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:8000", "http://127.0.0.1:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class TransactionIn(BaseModel):
    date: str
    amount: float = Field(gt=0)
    category: str = Field(min_length=1)
    description: str = ""
    type: Literal["Expense", "Income"] = "Expense"
    payment_method: str = "UPI"
    notes: str = ""


class SettingsPatch(BaseModel):
    user_name: str | None = None
    currency: str | None = None
    dark_mode: bool | None = None
    monthly_budget: float | None = Field(default=None, ge=0)
    category_budgets: dict[str, float] | None = None


class CategoryIn(BaseModel):
    name: str = Field(min_length=1)
    type: Literal["Expense", "Income"] = "Expense"


def _serialize_transactions(df: pd.DataFrame) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    for idx, row in df.iterrows():
        records.append({
            "id": int(idx),
            "date": row["Date"].strftime("%Y-%m-%d") if pd.notna(row["Date"]) else "",
            "amount": round(float(row["Amount"]), 2),
            "category": str(row["Category"]),
            "description": str(row["Description"]) or str(row["Category"]),
            "type": str(row["Type"]),
            "payment_method": str(row["Payment Method"]) or "—",
            "notes": str(row["Notes"]),
        })
    # Sort newest first while keeping original CSV row index as `id`
    records.sort(key=lambda r: (r["date"] or "0000-00-00", r["id"]), reverse=True)
    return records


def _build_state_response() -> dict[str, Any]:
    df = load_data()
    settings = load_settings()
    return {
        "transactions": _serialize_transactions(df),
        "settings": settings,
        "expense_categories": get_expense_categories(settings),
        "income_categories": get_income_categories(settings),
        "payment_methods": PAYMENT_METHODS,
        "alerts": build_alerts(df, settings),
    }


@app.get("/api/state")
def get_state() -> dict[str, Any]:
    return _build_state_response()


@app.post("/api/transactions")
def add_transaction(payload: TransactionIn) -> dict[str, Any]:
    df = load_data()
    parsed_date = pd.to_datetime(payload.date, errors="coerce")
    if pd.isna(parsed_date):
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")

    new_row = pd.DataFrame([{
        "Date": parsed_date,
        "Amount": float(payload.amount),
        "Category": payload.category.strip(),
        "Description": payload.description.strip() or payload.category.strip(),
        "Type": payload.type,
        "Payment Method": payload.payment_method.strip() or "—",
        "Notes": payload.notes.strip(),
    }])
    updated = pd.concat([df, new_row], ignore_index=True)
    save_data(updated)
    return _build_state_response()


@app.put("/api/transactions/{row_id}")
def update_transaction(row_id: int, payload: TransactionIn) -> dict[str, Any]:
    df = load_data()
    if row_id not in df.index:
        raise HTTPException(status_code=404, detail="Transaction not found.")

    parsed_date = pd.to_datetime(payload.date, errors="coerce")
    if pd.isna(parsed_date):
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")

    df.loc[row_id, "Date"] = parsed_date
    df.loc[row_id, "Amount"] = float(payload.amount)
    df.loc[row_id, "Category"] = payload.category.strip()
    df.loc[row_id, "Description"] = payload.description.strip() or payload.category.strip()
    df.loc[row_id, "Type"] = payload.type
    df.loc[row_id, "Payment Method"] = payload.payment_method.strip() or "—"
    df.loc[row_id, "Notes"] = payload.notes.strip()

    save_data(df)
    return _build_state_response()


@app.delete("/api/transactions/{row_id}")
def delete_transaction(row_id: int) -> dict[str, Any]:
    df = load_data()
    if row_id not in df.index:
        raise HTTPException(status_code=404, detail="Transaction not found.")

    updated = df.drop(row_id).reset_index(drop=True)
    save_data(updated)
    return _build_state_response()


@app.put("/api/settings")
def update_settings(patch: SettingsPatch) -> dict[str, Any]:
    settings = load_settings()
    if patch.user_name is not None:
        settings["user_name"] = patch.user_name.strip() or "Yaser"
    if patch.currency is not None:
        settings["currency"] = patch.currency
    if patch.dark_mode is not None:
        settings["dark_mode"] = bool(patch.dark_mode)
    if patch.monthly_budget is not None:
        settings["monthly_budget"] = float(patch.monthly_budget)
    if patch.category_budgets is not None:
        settings["category_budgets"] = {k: max(0.0, float(v)) for k, v in patch.category_budgets.items()}
    save_settings(settings)
    return _build_state_response()


@app.post("/api/categories")
def add_category(payload: CategoryIn) -> dict[str, Any]:
    settings = load_settings()
    name = payload.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Category name is required.")

    existing = get_expense_categories(settings) if payload.type == "Expense" else get_income_categories(settings)
    if name.lower() in [c.lower() for c in existing]:
        raise HTTPException(status_code=409, detail=f"Category '{name}' already exists.")

    key = "custom_expense_categories" if payload.type == "Expense" else "custom_income_categories"
    settings.setdefault(key, []).append(name)
    save_settings(settings)
    return _build_state_response()


@app.get("/api/export")
def export_csv() -> Response:
    df = normalize_dataframe(load_data())
    if not df.empty:
        df["Date"] = df["Date"].dt.strftime("%Y-%m-%d")
    csv_bytes = df.to_csv(index=False).encode("utf-8")
    return Response(
        content=csv_bytes,
        media_type="text/csv",
        headers={"Content-Disposition": 'attachment; filename="expenses.csv"'},
    )


@app.post("/api/import")
async def import_csv(
    file: UploadFile = File(...),
    mode: Literal["append", "replace"] = Form("append"),
) -> dict[str, Any]:
    content = await file.read()
    try:
        raw = pd.read_csv(io.BytesIO(content))
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not read CSV file: {exc}")

    missing = [c for c in REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise HTTPException(status_code=400, detail=f"Missing required column(s): {', '.join(missing)}")

    cleaned = raw.copy()
    cleaned["Date"] = pd.to_datetime(cleaned["Date"], errors="coerce")
    cleaned["Amount"] = pd.to_numeric(cleaned["Amount"], errors="coerce")
    invalid_mask = cleaned["Date"].isna() | cleaned["Amount"].isna()
    skipped = int(invalid_mask.sum())
    cleaned = cleaned[~invalid_mask].reset_index(drop=True)

    if cleaned.empty:
        raise HTTPException(status_code=400, detail="No valid rows found in the uploaded CSV.")

    cleaned = normalize_dataframe(cleaned)
    current = load_data()
    updated = (
        pd.concat([current, cleaned[ALL_COLUMNS]], ignore_index=True)
        if mode == "append"
        else cleaned[ALL_COLUMNS].reset_index(drop=True)
    )
    save_data(updated)
    state = _build_state_response()
    state["imported_count"] = len(cleaned)
    state["skipped_count"] = skipped
    return state


# Serve built React SPA when present
DIST_DIR = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if DIST_DIR.exists():
    assets_dir = DIST_DIR / "assets"
    if assets_dir.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

    @app.get("/{full_path:path}")
    def serve_spa(full_path: str) -> FileResponse:
        candidate = DIST_DIR / full_path
        if full_path and candidate.is_file():
            return FileResponse(str(candidate))
        return FileResponse(str(DIST_DIR / "index.html"))
