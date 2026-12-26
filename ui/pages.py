"""All six redesigned fintech SaaS pages for Smart Expense Tracker."""

from __future__ import annotations

import html
from typing import Any

import pandas as pd
import streamlit as st

from core.data import (
    ALL_COLUMNS,
    CURRENCY_OPTIONS,
    REQUIRED_COLUMNS,
    available_months,
    build_alerts,
    category_breakdown,
    compute_summary,
    filter_transactions,
    format_currency,
    get_expense_categories,
    get_income_categories,
    normalize_dataframe,
    save_data,
    save_settings,
)
from ui.components import (
    render_chart_donut,
    render_chart_income_vs_expense,
    render_chart_trend,
    render_empty_state,
    render_kpi_grid,
    render_section_header,
    render_top_header,
    render_transaction_list,
)
from ui.theme import get_category_meta, icon_svg


def _trigger_add_modal(tx_type: str = "Expense") -> None:
    st.session_state.modal_nonce = st.session_state.get("modal_nonce", 0) + 1
    st.session_state.modal_edit_index = None
    st.session_state.modal_default_type = tx_type
    st.session_state.open_tx_modal = True
    st.rerun()


def _trigger_edit_modal(row_index: int) -> None:
    st.session_state.modal_nonce = st.session_state.get("modal_nonce", 0) + 1
    st.session_state.modal_edit_index = int(row_index)
    st.session_state.open_tx_modal = True
    st.rerun()


def _navigate(page_name: str) -> None:
    st.session_state.active_page = page_name
    st.rerun()


# ============================================================
# 1. DASHBOARD
# ============================================================
def page_dashboard(df: pd.DataFrame, theme: dict[str, str], settings: dict[str, Any]) -> None:
    symbol = settings.get("currency", "₹")
    alerts = build_alerts(df, settings)
    search_query = render_top_header(theme, settings, alerts, show_search=True)

    summary = compute_summary(df)
    render_kpi_grid(summary, theme, symbol)

    # Quick Actions
    qa1, qa2, qa3, qa4, _ = st.columns([1.25, 1.15, 1.3, 1.1, 2.0])
    with qa1:
        if st.button("Add Expense", type="primary", icon=":material/add:", width="stretch", key="qa_add_exp"):
            _trigger_add_modal("Expense")
    with qa2:
        if st.button("Add Income", type="secondary", icon=":material/south_west:", width="stretch", key="qa_add_inc"):
            _trigger_add_modal("Income")
    with qa3:
        if st.button("View Transactions", type="secondary", icon=":material/receipt_long:", width="stretch", key="qa_view_tx"):
            _navigate("Transactions")
    with qa4:
        if st.button("Set Budget", type="secondary", icon=":material/account_balance_wallet:", width="stretch", key="qa_set_budget"):
            _navigate("Budgets")

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    # Main Analytics Row: Income vs Expenses + Expense Breakdown Donut
    col_left, col_right = st.columns([1.55, 1.0], gap="medium")
    with col_left:
        with st.container(border=True):
            render_section_header(
                "Income vs Expenses",
                "Monthly cashflow comparison across recorded periods",
            )
            render_chart_income_vs_expense(df, theme, symbol)

    with col_right:
        with st.container(border=True):
            render_section_header(
                "Expense Breakdown",
                "Distribution by spending category",
            )
            render_chart_donut(df, theme, symbol)

    st.markdown("<div style='height:0.4rem;'></div>", unsafe_allow_html=True)

    # Spending Trends Row
    with st.container(border=True):
        th1, th2 = st.columns([3.0, 1.2], vertical_alignment="center")
        with th1:
            render_section_header(
                "Spending Trends",
                "Track how your expenses evolve over time",
            )
        with th2:
            granularity = st.segmented_control(
                "Granularity",
                options=["Weekly", "Monthly"],
                default="Monthly",
                label_visibility="collapsed",
                key="dash_trend_granularity",
                width="stretch",
            ) or "Monthly"
        render_chart_trend(df, theme, symbol, granularity=granularity)

    st.markdown("<div style='height:0.4rem;'></div>", unsafe_allow_html=True)

    # Recent Transactions Row
    with st.container(border=True):
        rh1, rh2 = st.columns([3.5, 1.0], vertical_alignment="center")
        with rh1:
            sub = (
                f'Showing matches for "{search_query}"'
                if search_query.strip()
                else "Your latest recorded financial activity"
            )
            render_section_header("Recent Transactions", sub)
        with rh2:
            if st.button("View all →", type="tertiary", width="stretch", key="dash_view_all"):
                _navigate("Transactions")

        recent_df = filter_transactions(df, query=search_query)
        render_transaction_list(recent_df, theme, symbol, limit=6)


# ============================================================
# 2. TRANSACTIONS (Add, Filter, Update, Delete, Export)
# ============================================================
def page_transactions(df: pd.DataFrame, theme: dict[str, str], settings: dict[str, Any]) -> None:
    symbol = settings.get("currency", "₹")
    alerts = build_alerts(df, settings)
    render_top_header(
        theme,
        settings,
        alerts,
        title="Transactions",
        subtitle="Search, filter, add, edit, and manage all your records",
        show_search=False,
    )

    # Action bar
    ab1, ab2, ab3, _ = st.columns([1.3, 1.2, 1.2, 3.0], vertical_alignment="center")
    with ab1:
        if st.button("New Transaction", type="primary", icon=":material/add:", width="stretch", key="tx_new_btn"):
            _trigger_add_modal("Expense")
    with ab2:
        if st.button("Add Income", type="secondary", icon=":material/south_west:", width="stretch", key="tx_inc_btn"):
            _trigger_add_modal("Income")
    with ab3:
        export_df = normalize_dataframe(df)
        if not export_df.empty:
            export_df["Date"] = export_df["Date"].dt.strftime("%Y-%m-%d")
        csv_bytes = export_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Export CSV",
            data=csv_bytes,
            file_name="expenses.csv",
            mime="text/csv",
            disabled=df.empty,
            icon=":material/download:",
            width="stretch",
        )

    st.markdown("<div style='height:0.45rem;'></div>", unsafe_allow_html=True)

    # Filters card
    with st.container(border=True):
        f1, f2, f3, f4 = st.columns([2.0, 1.15, 1.5, 1.5], vertical_alignment="bottom")
        with f1:
            query = st.text_input(
                "Search",
                placeholder="Description, category, payment method, notes…",
                key="tx_search",
                icon=":material/search:",
            )
        with f2:
            tx_type = st.selectbox("Type", ["All", "Expense", "Income"], key="tx_type_filter")

        all_cats = sorted(set(
            get_expense_categories(settings)
            + get_income_categories(settings)
            + (df["Category"].dropna().unique().tolist() if not df.empty else [])
        ))
        with f3:
            sel_cats = st.multiselect(
                "Categories",
                options=all_cats,
                default=[],
                placeholder="All categories",
                key="tx_cat_filter",
            )
        with f4:
            dated = df.dropna(subset=["Date"])
            if not dated.empty:
                min_d = dated["Date"].min().date()
                max_d = dated["Date"].max().date()
                date_range = st.date_input(
                    "Date Range",
                    value=(min_d, max_d),
                    key="tx_date_range",
                )
            else:
                date_range = None
                st.caption("No dates yet")

    start_d, end_d = None, None
    if isinstance(date_range, (tuple, list)) and len(date_range) == 2:
        start_d, end_d = date_range[0], date_range[1]
    elif isinstance(date_range, (tuple, list)) and len(date_range) == 1:
        start_d = date_range[0]

    filtered = filter_transactions(
        df,
        query=query,
        tx_type=tx_type,
        categories=sel_cats if sel_cats else None,
        start_date=start_d,
        end_date=end_d,
    )

    # Mini summary strip for filtered results
    f_inc = float(filtered.loc[filtered["Type"] == "Income", "Amount"].sum())
    f_exp = float(filtered.loc[filtered["Type"] == "Expense", "Amount"].sum())
    f_net = f_inc - f_exp
    st.html(
        f"""
        <div class="fx-stat-strip">
            <div class="fx-stat-box">
                <div class="fx-stat-label">Matching Records</div>
                <div class="fx-stat-val">{len(filtered)}</div>
            </div>
            <div class="fx-stat-box">
                <div class="fx-stat-label">Filtered Income</div>
                <div class="fx-stat-val" style="color:var(--success);">{html.escape(format_currency(f_inc, symbol))}</div>
            </div>
            <div class="fx-stat-box">
                <div class="fx-stat-label">Filtered Expenses</div>
                <div class="fx-stat-val" style="color:var(--danger);">{html.escape(format_currency(f_exp, symbol))}</div>
            </div>
            <div class="fx-stat-box">
                <div class="fx-stat-label">Net Cashflow</div>
                <div class="fx-stat-val">{html.escape(format_currency(f_net, symbol, signed=True))}</div>
            </div>
        </div>
        """
    )

    tab_ledger, tab_manage = st.tabs(["Ledger View", "Edit / Delete"])

    with tab_ledger:
        render_transaction_list(filtered, theme, symbol)

    with tab_manage:
        if filtered.empty:
            render_empty_state(
                "inbox",
                "Nothing to edit",
                "Add a transaction or clear filters to manage existing records.",
                theme,
            )
        else:
            with st.container(border=True):
                render_section_header(
                    "Manage Transactions",
                    "Choose any record below to edit its details or delete it.",
                )
                option_indices = filtered.index.tolist()

                def _fmt_option(idx: int) -> str:
                    r = df.loc[idx]
                    d_str = r["Date"].strftime("%Y-%m-%d") if pd.notna(r["Date"]) else "—"
                    amt = format_currency(float(r["Amount"]), symbol)
                    return f"{d_str}  •  {r['Description'] or r['Category']}  ({r['Type']} · {amt})"

                selected_idx = st.selectbox(
                    "Select transaction",
                    options=option_indices,
                    format_func=_fmt_option,
                    key="manage_tx_select",
                )
                m1, m2, _ = st.columns([1.2, 1.0, 3.0])
                with m1:
                    if st.button("Edit Transaction", type="primary", icon=":material/edit:", width="stretch", key="manage_edit_btn"):
                        _trigger_edit_modal(selected_idx)
                with m2:
                    if st.button("Delete", type="secondary", icon=":material/delete:", width="stretch", key="manage_del_btn"):
                        st.session_state.data = df.drop(selected_idx).reset_index(drop=True)
                        save_data(st.session_state.data)
                        st.toast("Transaction deleted.", icon=":material/delete:")
                        st.rerun()

                display_df = filtered.copy()
                display_df["Date"] = display_df["Date"].dt.date
                st.dataframe(
                    display_df,
                    width="stretch",
                    hide_index=True,
                    column_config={
                        "Amount": st.column_config.NumberColumn("Amount", format=f"{symbol}%.2f"),
                        "Date": st.column_config.DateColumn("Date", format="MMM DD, YYYY"),
                    },
                )


# ============================================================
# 3. ANALYTICS
# ============================================================
def page_analytics(df: pd.DataFrame, theme: dict[str, str], settings: dict[str, Any]) -> None:
    symbol = settings.get("currency", "₹")
    alerts = build_alerts(df, settings)
    render_top_header(
        theme,
        settings,
        alerts,
        title="Analytics",
        subtitle="Deep insights into your spending patterns and cashflow",
        show_search=False,
    )

    if df.empty:
        render_empty_state(
            "chart-pie",
            "No analytics data yet",
            "Add transactions to unlock cashflow comparisons, category charts, and trends.",
            theme,
        )
        return

    # Optional date filter
    fc1, fc2, _ = st.columns([1.8, 1.4, 3.2], vertical_alignment="bottom")
    dated = df.dropna(subset=["Date"])
    filtered = df.copy()
    with fc1:
        if not dated.empty:
            min_d, max_d = dated["Date"].min().date(), dated["Date"].max().date()
            dr = st.date_input("Date Range", value=(min_d, max_d), key="analytics_date_range")
            if isinstance(dr, (tuple, list)) and len(dr) == 2:
                filtered = filter_transactions(df, start_date=dr[0], end_date=dr[1])
    with fc2:
        granularity = st.segmented_control(
            "Trend View",
            options=["Daily", "Weekly", "Monthly"],
            default="Monthly",
            key="analytics_granularity",
            width="stretch",
        ) or "Monthly"

    expenses = filtered[filtered["Type"] == "Expense"]
    income = filtered[filtered["Type"] == "Income"]
    total_exp = float(expenses["Amount"].sum())
    total_inc = float(income["Amount"].sum())
    avg_exp = float(expenses["Amount"].mean()) if not expenses.empty else 0.0
    max_exp = float(expenses["Amount"].max()) if not expenses.empty else 0.0
    savings_rate = ((total_inc - total_exp) / total_inc * 100.0) if total_inc > 0 else None
    bd = category_breakdown(filtered, tx_type="Expense")
    top_cat = str(bd.iloc[0]["Category"]) if not bd.empty else "—"

    savings_rate_str = f"{savings_rate:.1f}%" if savings_rate is not None else "—"
    st.html(
        f"""
        <div class="fx-stat-strip">
            <div class="fx-stat-box">
                <div class="fx-stat-label">Average Expense</div>
                <div class="fx-stat-val">{html.escape(format_currency(avg_exp, symbol))}</div>
            </div>
            <div class="fx-stat-box">
                <div class="fx-stat-label">Highest Expense</div>
                <div class="fx-stat-val">{html.escape(format_currency(max_exp, symbol))}</div>
            </div>
            <div class="fx-stat-box">
                <div class="fx-stat-label">Savings Rate</div>
                <div class="fx-stat-val">{html.escape(savings_rate_str)}</div>
            </div>
            <div class="fx-stat-box">
                <div class="fx-stat-label">Top Spending Category</div>
                <div class="fx-stat-val">{html.escape(top_cat)}</div>
            </div>
        </div>
        """
    )

    c1, c2 = st.columns([1.45, 1.0], gap="medium")
    with c1:
        with st.container(border=True):
            render_section_header("Income vs Expenses", "Side-by-side monthly performance")
            render_chart_income_vs_expense(filtered, theme, symbol)
    with c2:
        with st.container(border=True):
            render_section_header("Expense Breakdown", "Share of total expenses by category")
            render_chart_donut(filtered, theme, symbol)

    st.markdown("<div style='height:0.4rem;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        render_section_header(f"{granularity} Spending Trend", "Filtered expense trajectory")
        render_chart_trend(filtered, theme, symbol, granularity=granularity)

    st.markdown("<div style='height:0.4rem;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        render_section_header("Category Summary Table", "Expense totals, transaction counts, and shares")
        if bd.empty:
            render_empty_state("tag", "No expense categories", "No expenses in the selected date range.", theme)
        else:
            st.dataframe(
                bd,
                width="stretch",
                hide_index=True,
                column_config={
                    "Amount": st.column_config.NumberColumn("Total Amount", format=f"{symbol}%.2f"),
                    "Count": st.column_config.NumberColumn("Transactions", format="%d"),
                    "Share": st.column_config.ProgressColumn("Share (%)", format="%.1f%%", min_value=0, max_value=100),
                },
            )


# ============================================================
# 4. BUDGETS
# ============================================================
def page_budgets(df: pd.DataFrame, theme: dict[str, str], settings: dict[str, Any]) -> None:
    symbol = settings.get("currency", "₹")
    alerts = build_alerts(df, settings)
    render_top_header(
        theme,
        settings,
        alerts,
        title="Budgets",
        subtitle="Set monthly spending limits and track category progress",
        show_search=False,
    )

    months = available_months(df)
    top_c1, top_c2, top_c3 = st.columns([1.4, 1.4, 1.0], vertical_alignment="bottom")
    with top_c1:
        selected_month = st.selectbox("Tracking Month", months, key="budget_month")
    with top_c2:
        new_budget = st.number_input(
            f"Monthly Budget ({symbol})",
            min_value=0.0,
            value=float(settings.get("monthly_budget", 0.0)),
            step=500.0,
            key="budget_input",
        )
    with top_c3:
        if st.button("Save Budget", type="primary", icon=":material/save:", width="stretch", key="save_budget_btn"):
            settings["monthly_budget"] = float(new_budget)
            save_settings(settings)
            st.toast("Monthly budget saved.", icon=":material/check_circle:")
            st.rerun()

    dated = df.dropna(subset=["Date"]).copy()
    if not dated.empty:
        month_df = dated[
            (dated["Date"].dt.to_period("M").astype(str) == selected_month)
            & (dated["Type"] == "Expense")
        ]
    else:
        month_df = df.iloc[0:0]

    spent = float(month_df["Amount"].sum())
    budget = float(new_budget)
    remaining = budget - spent

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        render_section_header(f"Overall Budget — {selected_month}", "Total expenses vs monthly spending target")
        b1, b2, b3 = st.columns(3)
        b1.metric("Monthly Budget", format_currency(budget, symbol))
        b2.metric("Spent", format_currency(spent, symbol))
        b3.metric("Remaining", format_currency(remaining, symbol))

        if budget > 0:
            pct = spent / budget
            st.progress(min(pct, 1.0), text=f"{pct * 100:.1f}% of monthly budget used")
            if spent > budget:
                st.error(f"Budget exceeded by {format_currency(spent - budget, symbol)}.")
            elif pct >= 0.8:
                st.warning("You have used 80% or more of your monthly budget.")
            else:
                st.success(f"You're on track with {format_currency(remaining, symbol)} remaining.")
        else:
            st.info("Enter a monthly budget above and click Save Budget to activate tracking alerts.")

    st.markdown("<div style='height:0.45rem;'></div>", unsafe_allow_html=True)

    # Per-category budget controls
    with st.container(border=True):
        render_section_header(
            "Category Budgets",
            "Optional monthly limits per expense category",
        )
        cat_budgets = dict(settings.get("category_budgets", {}))
        exp_cats = get_expense_categories(settings)
        spent_by_cat = month_df.groupby("Category")["Amount"].sum().to_dict() if not month_df.empty else {}

        for cat in exp_cats:
            meta = get_category_meta(cat)
            cat_spent = float(spent_by_cat.get(cat, 0.0))
            cat_limit = float(cat_budgets.get(cat, 0.0))
            pct = min((cat_spent / cat_limit) * 100.0, 100.0) if cat_limit > 0 else 0.0
            bar_color = (
                theme["danger"] if (cat_limit > 0 and cat_spent > cat_limit)
                else theme["warning"] if (cat_limit > 0 and cat_spent >= 0.8 * cat_limit)
                else meta["color"]
            )
            svg = icon_svg(meta["icon"], size=16, color=meta["color"])
            limit_txt = format_currency(cat_limit, symbol) if cat_limit > 0 else "No limit"
            st.html(
                f"""
                <div class="fx-budget-card">
                    <div class="fx-budget-row">
                        <span class="fx-budget-name">{svg} {html.escape(cat)}</span>
                        <span class="fx-budget-nums"><strong>{html.escape(format_currency(cat_spent, symbol))}</strong> / {html.escape(limit_txt)}</span>
                    </div>
                    <div class="fx-mini-bar">
                        <div class="fx-mini-bar-fill" style="width:{pct:.1f}%;background:{bar_color};"></div>
                    </div>
                </div>
                """
            )

        with st.expander("Edit category limits"):
            cols = st.columns(2)
            updated_limits: dict[str, float] = {}
            for i, cat in enumerate(exp_cats):
                with cols[i % 2]:
                    updated_limits[cat] = st.number_input(
                        f"{cat} ({symbol})",
                        min_value=0.0,
                        value=float(cat_budgets.get(cat, 0.0)),
                        step=500.0,
                        key=f"cat_budget_{cat}",
                    )
            if st.button("Save Category Limits", type="primary", icon=":material/check:", key="save_cat_budgets"):
                settings["category_budgets"] = updated_limits
                save_settings(settings)
                st.toast("Category budgets updated.", icon=":material/check_circle:")
                st.rerun()

    st.markdown("<div style='height:0.45rem;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        render_section_header(f"Expenses in {selected_month}", f"{len(month_df)} expense record(s)")
        render_transaction_list(month_df, theme, symbol)


# ============================================================
# 5. CATEGORIES
# ============================================================
def page_categories(df: pd.DataFrame, theme: dict[str, str], settings: dict[str, Any]) -> None:
    symbol = settings.get("currency", "₹")
    alerts = build_alerts(df, settings)
    render_top_header(
        theme,
        settings,
        alerts,
        title="Categories",
        subtitle="Explore spending and income distribution across categories",
        show_search=False,
    )

    tab_view = st.segmented_control(
        "Category Type",
        options=["Expense", "Income"],
        default="Expense",
        key="cat_page_type",
    ) or "Expense"

    cats = get_expense_categories(settings) if tab_view == "Expense" else get_income_categories(settings)
    subset = df[df["Type"] == tab_view]
    total_amt = float(subset["Amount"].sum())
    grouped = subset.groupby("Category").agg(Amount=("Amount", "sum"), Count=("Amount", "count")).to_dict("index")

    cards_html = ['<div class="fx-cat-grid">']
    for cat in cats:
        meta = get_category_meta(cat)
        info = grouped.get(cat, {"Amount": 0.0, "Count": 0})
        amt = float(info["Amount"])
        cnt = int(info["Count"])
        share = (amt / total_amt * 100.0) if total_amt > 0 else 0.0
        svg = icon_svg(meta["icon"], size=18, color=meta["color"])
        tx_word = "transaction" if cnt == 1 else "transactions"
        cards_html.append(
            f"""
            <div class="fx-cat-card">
                <div class="fx-cat-card-top">
                    <div class="fx-cat-card-title">
                        <span class="fx-kpi-icon" style="background:{meta['soft']};">{svg}</span>
                        <span>{html.escape(cat)}</span>
                    </div>
                </div>
                <div class="fx-cat-card-val">{html.escape(format_currency(amt, symbol))}</div>
                <div class="fx-mini-bar">
                    <div class="fx-mini-bar-fill" style="width:{share:.1f}%;background:{meta['color']};"></div>
                </div>
                <div class="fx-cat-card-meta">
                    <span>{cnt} {tx_word}</span>
                    <span>{share:.1f}% of {tab_view.lower()}s</span>
                </div>
            </div>
            """
        )
    cards_html.append("</div>")
    st.html("".join(cards_html))

    st.markdown("<div style='height:0.85rem;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        render_section_header("Add Custom Category", "Create a new category tailored to your finances")
        c1, c2, c3 = st.columns([2.2, 1.3, 1.1], vertical_alignment="bottom")
        with c1:
            new_cat_name = st.text_input("Category Name", placeholder="e.g., Subscriptions, Gym, Bonus", key="new_cat_name")
        with c2:
            new_cat_type = st.selectbox("Type", ["Expense", "Income"], key="new_cat_type")
        with c3:
            if st.button("Add Category", type="primary", icon=":material/add:", width="stretch", key="add_cat_btn"):
                clean = new_cat_name.strip()
                existing = get_expense_categories(settings) if new_cat_type == "Expense" else get_income_categories(settings)
                if not clean:
                    st.error("Please enter a category name.")
                elif clean.lower() in [e.lower() for e in existing]:
                    st.warning(f"'{clean}' already exists.")
                else:
                    key_name = "custom_expense_categories" if new_cat_type == "Expense" else "custom_income_categories"
                    settings.setdefault(key_name, []).append(clean)
                    save_settings(settings)
                    st.toast(f"Added {new_cat_type.lower()} category: {clean}", icon=":material/check_circle:")
                    st.rerun()


# ============================================================
# 6. SETTINGS (Appearance, Profile, Currency, Import/Export)
# ============================================================
def page_settings(df: pd.DataFrame, theme: dict[str, str], settings: dict[str, Any]) -> None:
    symbol = settings.get("currency", "₹")
    alerts = build_alerts(df, settings)
    render_top_header(
        theme,
        settings,
        alerts,
        title="Settings",
        subtitle="Customize appearance, profile preferences, and import/export CSV data",
        show_search=False,
    )

    c1, c2 = st.columns(2, gap="medium")

    with c1:
        with st.container(border=True):
            render_section_header("Profile & Preferences", "Personalize your workspace")
            name_val = st.text_input(
                "Display Name",
                value=settings.get("user_name", "Yaser"),
                key="settings_user_name",
            )
            curr_labels = list(CURRENCY_OPTIONS.keys())
            curr_vals = list(CURRENCY_OPTIONS.values())
            curr_idx = curr_vals.index(symbol) if symbol in curr_vals else 0
            selected_curr_label = st.selectbox(
                "Currency",
                options=curr_labels,
                index=curr_idx,
                key="settings_currency",
            )
            if st.button("Save Preferences", type="primary", icon=":material/save:", key="save_prefs_btn"):
                settings["user_name"] = name_val.strip() or "Yaser"
                settings["currency"] = CURRENCY_OPTIONS[selected_curr_label]
                save_settings(settings)
                st.toast("Preferences saved.", icon=":material/check_circle:")
                st.rerun()

    with c2:
        with st.container(border=True):
            render_section_header("Appearance", "Switch between light and dark themes")

            def _sync_settings_dark_mode() -> None:
                new_val = bool(st.session_state.get("settings_dark_toggle", False))
                st.session_state.settings["dark_mode"] = new_val
                st.session_state["sidebar_dark_toggle"] = new_val
                save_settings(st.session_state.settings)

            st.session_state["settings_dark_toggle"] = bool(settings.get("dark_mode", False))
            st.toggle(
                "Dark Mode",
                key="settings_dark_toggle",
                on_change=_sync_settings_dark_mode,
                help="Use a deep charcoal palette for comfortable low-light viewing.",
            )
            is_dark = bool(settings.get("dark_mode", False))

            st.caption(
                f"Active theme: **{'Dark' if is_dark else 'Light'}** · "
                f"Stored records: **{len(df)}** in `expenses.csv`"
            )

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    # Upload / Download CSV section (preserving original Upload/Download tab functionality)
    with st.container(border=True):
        render_section_header(
            "Import & Export Data",
            "Backup your transactions or bulk import from CSV",
        )
        export_df = normalize_dataframe(df)
        if not export_df.empty:
            export_df["Date"] = export_df["Date"].dt.strftime("%Y-%m-%d")
        csv_data = export_df.to_csv(index=False).encode("utf-8")

        d1, d2 = st.columns([2.5, 1.2], vertical_alignment="center")
        with d1:
            st.caption("Download all recorded income and expenses as a standard CSV file (`expenses.csv`).")
        with d2:
            st.download_button(
                "Download CSV",
                data=csv_data,
                file_name="expenses.csv",
                mime="text/csv",
                disabled=df.empty,
                icon=":material/download:",
                type="secondary",
                width="stretch",
            )

        st.divider()

        st.caption("Upload a CSV with required columns: `Date`, `Amount`, `Category`, `Description` (optional: `Type`, `Payment Method`, `Notes`).")
        uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"], key="settings_csv_upload")

        if uploaded_file is not None:
            try:
                raw_upload = pd.read_csv(uploaded_file)
            except Exception as exc:
                st.error(f"Could not read CSV file: {exc}")
            else:
                missing_cols = [c for c in REQUIRED_COLUMNS if c not in raw_upload.columns]
                if missing_cols:
                    st.error(f"Missing required column(s): {', '.join(missing_cols)}")
                else:
                    cleaned = raw_upload.copy()
                    cleaned["Date"] = pd.to_datetime(cleaned["Date"], errors="coerce")
                    cleaned["Amount"] = pd.to_numeric(cleaned["Amount"], errors="coerce")
                    invalid_mask = cleaned["Date"].isna() | cleaned["Amount"].isna()
                    if invalid_mask.any():
                        st.warning(f"{int(invalid_mask.sum())} row(s) have invalid Date or Amount and will be skipped.")
                        cleaned = cleaned[~invalid_mask].reset_index(drop=True)

                    if cleaned.empty:
                        st.warning("No valid rows found in the uploaded CSV.")
                    else:
                        cleaned = normalize_dataframe(cleaned)
                        preview = cleaned.copy()
                        preview["Date"] = preview["Date"].dt.date
                        st.dataframe(preview, width="stretch", hide_index=True)

                        mode = st.radio(
                            "Import mode",
                            ["Append to existing data", "Replace existing data"],
                            horizontal=True,
                            key="settings_import_mode",
                        )
                        if st.button("Import CSV", type="primary", icon=":material/upload:", key="settings_import_btn"):
                            if mode == "Append to existing data":
                                st.session_state.data = pd.concat([df, cleaned[ALL_COLUMNS]], ignore_index=True)
                            else:
                                st.session_state.data = cleaned[ALL_COLUMNS].reset_index(drop=True)
                            save_data(st.session_state.data)
                            st.toast(f"Imported {len(cleaned)} record(s).", icon=":material/check_circle:")
                            st.rerun()
