"""Reusable fintech UI components, Altair charts, and transaction modal."""

from __future__ import annotations

import html
from datetime import date, datetime
from typing import Any

import altair as alt
import pandas as pd
import streamlit as st

from core.data import (
    PAYMENT_METHODS,
    category_breakdown,
    format_currency,
    get_expense_categories,
    get_income_categories,
    monthly_cashflow,
    save_data,
    spending_trend,
)
from ui.theme import get_category_meta, icon_svg


def get_initials(name: str) -> str:
    """Build 1-2 letter uppercase initials from a user name."""
    parts = [p for p in str(name).strip().split() if p]
    if not parts:
        return "SE"
    if len(parts) == 1:
        return parts[0][:2].upper()
    return (parts[0][0] + parts[-1][0]).upper()


def get_greeting(user_name: str) -> str:
    """Return a time-aware personalized greeting."""
    hour = datetime.now().hour
    if hour < 12:
        salutation = "Good morning"
    elif hour < 17:
        salutation = "Good afternoon"
    else:
        salutation = "Good evening"
    safe_name = html.escape(user_name.strip() or "there")
    return f"{salutation}, {safe_name}"


def render_brand_logo() -> None:
    """Render sidebar application brand mark and name."""
    logo_svg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" '
        'fill="none" stroke="#FFFFFF" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"/>'
        '</svg>'
    )
    st.html(
        f"""
        <div class="fx-brand">
            <div class="fx-brand-mark">{logo_svg}</div>
            <div class="fx-brand-text">
                <span class="fx-brand-name">Smart Expense</span>
                <span class="fx-brand-sub">Finance Tracker</span>
            </div>
        </div>
        """
    )


def render_profile_card(user_name: str, subtitle: str = "Personal Account") -> None:
    """Render bottom sidebar user profile card."""
    initials = html.escape(get_initials(user_name))
    safe_name = html.escape(user_name.strip() or "User")
    safe_sub = html.escape(subtitle)
    st.html(
        f"""
        <div class="fx-profile-card">
            <div class="fx-avatar">{initials}</div>
            <div class="fx-profile-meta">
                <span class="fx-profile-name">{safe_name}</span>
                <span class="fx-profile-role">{safe_sub}</span>
            </div>
        </div>
        """
    )


def render_top_header(
    theme: dict[str, str],
    settings: dict[str, Any],
    alerts: list[dict[str, str]],
    title: str | None = None,
    subtitle: str | None = None,
    show_search: bool = True,
) -> str:
    """Render top SaaS header bar with greeting/title, search, alerts popover, and avatar."""
    user_name = settings.get("user_name", "Yaser")
    today_str = date.today().strftime("%A, %B %d, %Y")
    heading = html.escape(title) if title else get_greeting(user_name)
    sub = html.escape(subtitle) if subtitle else today_str
    initials = html.escape(get_initials(user_name))
    safe_name = html.escape(user_name.strip() or "User")

    if show_search:
        c_title, c_search, c_bell, c_user = st.columns([3.2, 2.0, 0.52, 1.05], vertical_alignment="center")
    else:
        c_title, c_bell, c_user = st.columns([5.2, 0.52, 1.05], vertical_alignment="center")
        c_search = None

    with c_title:
        heading_class = "fx-page-title" if title else "fx-greeting"
        st.html(
            f"""
            <div class="fx-header-left">
                <div class="{heading_class}">{heading}</div>
                <div class="fx-subtitle">{sub}</div>
            </div>
            """
        )

    query = ""
    if c_search is not None:
        with c_search:
            query = st.text_input(
                "Search",
                placeholder="Search transactions, categories…",
                label_visibility="collapsed",
                key="global_search_input",
                icon=":material/search:",
            )

    with c_bell:
        level_colors = {
            "danger": theme["danger"],
            "warning": theme["warning"],
            "success": theme["success"],
            "info": theme["primary"],
        }
        with st.popover("", icon=":material/notifications:", help="Notifications", width="stretch"):
            st.markdown("**Notifications**")
            for alert in alerts:
                dot_color = level_colors.get(alert["level"], theme["primary"])
                safe_text = html.escape(alert["text"])
                st.html(
                    f"""
                    <div class="fx-alert-item">
                        <span class="fx-alert-dot" style="background:{dot_color};"></span>
                        <span>{safe_text}</span>
                    </div>
                    """
                )

    with c_user:
        st.html(
            f"""
            <div class="fx-header-right">
                <div class="fx-header-pill">
                    <span class="fx-header-avatar">{initials}</span>
                    <span>{safe_name}</span>
                </div>
            </div>
            """
        )

    return query


def _delta_badge_html(delta: float | None, invert_good: bool = False) -> str:
    if delta is None:
        return '<span class="fx-delta fx-delta-neutral">— No prior data</span>'
    is_positive_num = delta >= 0
    arrow = "↑" if is_positive_num else "↓"
    good = (not is_positive_num) if invert_good else is_positive_num
    cls = "fx-delta-pos" if good else "fx-delta-neg"
    return f'<span class="fx-delta {cls}">{arrow} {abs(delta):.1f}%</span>'


def render_kpi_grid(summary: dict[str, Any], theme: dict[str, str], symbol: str) -> None:
    """Render the 4 primary financial summary cards."""
    cards = [
        {
            "label": "Total Balance",
            "value": format_currency(summary["total_balance"], symbol),
            "icon": "wallet",
            "accent": theme["primary"],
            "soft": theme["primary_soft"],
            "delta": summary["balance_delta"],
            "invert": False,
            "note": "vs last month net",
        },
        {
            "label": "Total Income",
            "value": format_currency(summary["total_income"], symbol),
            "icon": "trending-up",
            "accent": theme["success"],
            "soft": theme["success_soft"],
            "delta": summary["income_delta"],
            "invert": False,
            "note": "vs last month",
        },
        {
            "label": "Total Expenses",
            "value": format_currency(summary["total_expenses"], symbol),
            "icon": "trending-down",
            "accent": theme["danger"],
            "soft": theme["danger_soft"],
            "delta": summary["expense_delta"],
            "invert": True,
            "note": "vs last month",
        },
        {
            "label": "Monthly Savings",
            "value": format_currency(summary["monthly_savings"], symbol),
            "icon": "piggy-bank",
            "accent": theme["secondary"],
            "soft": theme["secondary_soft"],
            "delta": summary["savings_delta"],
            "invert": False,
            "note": f"in {summary['ref_month']}",
        },
    ]

    html_parts = ['<div class="fx-kpi-grid">']
    for c in cards:
        badge = _delta_badge_html(c["delta"], invert_good=c["invert"])
        svg = icon_svg(c["icon"], size=18, color=c["accent"], stroke_width=2.0)
        html_parts.append(
            f"""
            <div class="fx-kpi-card" style="--accent:{c['accent']};">
                <div class="fx-kpi-top">
                    <span class="fx-kpi-label">{html.escape(c['label'])}</span>
                    <span class="fx-kpi-icon" style="background:{c['soft']};">{svg}</span>
                </div>
                <div class="fx-kpi-value">{html.escape(c['value'])}</div>
                <div class="fx-kpi-foot">
                    {badge}
                    <span>{html.escape(c['note'])}</span>
                </div>
            </div>
            """
        )
    html_parts.append("</div>")
    st.html("".join(html_parts))


def render_empty_state(icon_name: str, title: str, subtitle: str, theme: dict[str, str]) -> None:
    """Render an elegant empty state card."""
    svg = icon_svg(icon_name, size=22, color=theme["text_muted"], stroke_width=1.8)
    st.html(
        f"""
        <div class="fx-empty">
            <div class="fx-empty-icon">{svg}</div>
            <p class="fx-empty-title">{html.escape(title)}</p>
            <p class="fx-empty-sub">{html.escape(subtitle)}</p>
        </div>
        """
    )


def render_section_header(title: str, subtitle: str = "") -> None:
    """Render a clean card/section header."""
    sub_html = f'<p class="fx-section-sub">{html.escape(subtitle)}</p>' if subtitle else ""
    st.html(
        f"""
        <div class="fx-section-head">
            <div>
                <p class="fx-section-title">{html.escape(title)}</p>
                {sub_html}
            </div>
        </div>
        """
    )


def render_transaction_list(
    df: pd.DataFrame,
    theme: dict[str, str],
    symbol: str,
    limit: int | None = None,
) -> None:
    """Render modern responsive transaction ledger (desktop grid + mobile cards)."""
    if df.empty:
        render_empty_state(
            "inbox",
            "No transactions found",
            "Add your first expense or income, or adjust your search and filters.",
            theme,
        )
        return

    rows = df.sort_values("Date", ascending=False, na_position="last")
    if limit is not None:
        rows = rows.head(limit)

    parts = [
        '<div class="fx-tx-wrap">',
        """
        <div class="fx-tx-head">
            <div>Transaction</div>
            <div>Category</div>
            <div>Date</div>
            <div>Payment</div>
            <div style="text-align:right;">Amount</div>
        </div>
        """,
    ]

    for _, row in rows.iterrows():
        tx_type = str(row.get("Type", "Expense"))
        is_income = tx_type == "Income"
        category = str(row.get("Category", "Others"))
        meta = get_category_meta(category)
        svg = icon_svg(meta["icon"], size=17, color=meta["color"], stroke_width=2.0)

        desc = str(row.get("Description", "")).strip() or category
        notes = str(row.get("Notes", "")).strip()
        method = str(row.get("Payment Method", "—")).strip() or "—"
        tx_date = row["Date"].strftime("%b %d, %Y") if pd.notna(row["Date"]) else "—"
        raw_amt = float(row.get("Amount", 0.0))
        amt_str = format_currency(raw_amt if is_income else -raw_amt, symbol, signed=True)

        amt_cls = "fx-tx-amt-inc" if is_income else "fx-tx-amt-exp"
        type_cls = "fx-tx-type-inc" if is_income else "fx-tx-type-exp"
        note_html = f'<span class="fx-tx-note">{html.escape(notes)}</span>' if notes else ""

        parts.append(
            f"""
            <div class="fx-tx-row">
                <div class="fx-tx-main">
                    <div class="fx-tx-icon" style="background:{meta['soft']};">{svg}</div>
                    <div class="fx-tx-title-wrap">
                        <span class="fx-tx-title">{html.escape(desc)}</span>
                        {note_html}
                    </div>
                </div>
                <div class="fx-tx-cat-cell">
                    <span class="fx-cat-pill" style="background:{meta['soft']};color:{meta['color']};">
                        <span class="fx-cat-dot" style="background:{meta['color']};"></span>
                        {html.escape(category)}
                    </span>
                </div>
                <div class="fx-tx-date">{html.escape(tx_date)}</div>
                <div class="fx-tx-method">{html.escape(method)}</div>
                <div class="fx-tx-amount-col">
                    <span class="fx-tx-amount {amt_cls}">{html.escape(amt_str)}</span>
                    <span class="fx-tx-type {type_cls}">{html.escape(tx_type)}</span>
                </div>
            </div>
            """
        )

    parts.append("</div>")
    st.html("".join(parts))


def _base_chart_config(chart: alt.Chart, theme: dict[str, str]) -> alt.Chart:
    """Apply consistent transparent fintech styling to Altair charts."""
    return (
        chart.configure(background="transparent", font="Inter, -apple-system, sans-serif")
        .configure_view(stroke=None)
        .configure_axis(
            labelColor=theme["text_secondary"],
            titleColor=theme["text_secondary"],
            labelFontSize=11,
            gridColor=theme["grid_color"],
            gridDash=[3, 3],
            domainColor=theme["border"],
            tickColor="transparent",
        )
        .configure_legend(
            labelColor=theme["text_secondary"],
            titleColor=theme["text"],
            labelFontSize=11.5,
            orient="top",
            direction="horizontal",
            symbolType="circle",
            symbolSize=70,
        )
    )


def render_chart_income_vs_expense(df: pd.DataFrame, theme: dict[str, str], symbol: str) -> None:
    """Interactive grouped bar chart comparing monthly Income vs Expenses."""
    cf = monthly_cashflow(df)
    if cf.empty:
        render_empty_state(
            "trending-up",
            "No cashflow data yet",
            "Add income and expense entries to visualize monthly comparisons.",
            theme,
        )
        return

    cf = cf.copy()
    cf["Label"] = pd.to_datetime(cf["Month"] + "-01").dt.strftime("%b %Y")
    cf["Formatted"] = cf["Amount"].apply(lambda v: format_currency(v, symbol))

    chart = (
        alt.Chart(cf)
        .mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5, size=24)
        .encode(
            x=alt.X("Label:N", title=None, sort=None, axis=alt.Axis(labelAngle=0, grid=False)),
            xOffset=alt.XOffset("Type:N", sort=["Income", "Expense"]),
            y=alt.Y("Amount:Q", title=None, axis=alt.Axis(format="~s")),
            color=alt.Color(
                "Type:N",
                title=None,
                scale=alt.Scale(
                    domain=["Income", "Expense"],
                    range=[theme["success"], theme["primary"]],
                ),
            ),
            tooltip=[
                alt.Tooltip("Label:N", title="Month"),
                alt.Tooltip("Type:N", title="Type"),
                alt.Tooltip("Formatted:N", title="Amount"),
            ],
        )
        .properties(height=270)
    )
    st.altair_chart(_base_chart_config(chart, theme), width="stretch", theme=None)


def render_chart_donut(df: pd.DataFrame, theme: dict[str, str], symbol: str) -> None:
    """Interactive category breakdown donut chart with centered total and custom legend."""
    breakdown = category_breakdown(df, tx_type="Expense")
    if breakdown.empty:
        render_empty_state(
            "chart-pie",
            "No expenses recorded",
            "Log an expense to see your category distribution.",
            theme,
        )
        return

    bd = breakdown.copy()
    bd["Color"] = bd["Category"].apply(lambda c: get_category_meta(c)["color"])
    bd["Formatted"] = bd["Amount"].apply(lambda v: format_currency(v, symbol))
    bd["ShareLabel"] = bd["Share"].apply(lambda s: f"{s:.1f}%")

    total = float(bd["Amount"].sum())
    total_label = format_currency(total, symbol)

    arc = (
        alt.Chart(bd)
        .mark_arc(innerRadius=68, outerRadius=100, stroke=theme["surface"], strokeWidth=2.5)
        .encode(
            theta=alt.Theta("Amount:Q", stack=True),
            color=alt.Color(
                "Category:N",
                scale=alt.Scale(domain=bd["Category"].tolist(), range=bd["Color"].tolist()),
                legend=None,
            ),
            tooltip=[
                alt.Tooltip("Category:N", title="Category"),
                alt.Tooltip("Formatted:N", title="Amount"),
                alt.Tooltip("ShareLabel:N", title="Share"),
            ],
        )
    )

    center_df = pd.DataFrame([{"top": "TOTAL SPENT", "val": total_label}])
    top_text = (
        alt.Chart(center_df)
        .mark_text(dy=-10, fontSize=10, fontWeight="bold", color=theme["text_muted"])
        .encode(text="top:N")
    )
    val_text = (
        alt.Chart(center_df)
        .mark_text(dy=10, fontSize=15, fontWeight="bold", color=theme["text"])
        .encode(text="val:N")
    )

    chart = (arc + top_text + val_text).properties(height=230)
    st.altair_chart(_base_chart_config(chart, theme), width="stretch", theme=None)

    legend_parts = ['<div class="fx-legend">']
    for _, row in bd.iterrows():
        legend_parts.append(
            f"""
            <div class="fx-legend-row">
                <div class="fx-legend-left">
                    <span class="fx-legend-dot" style="background:{row['Color']};"></span>
                    <span>{html.escape(str(row['Category']))}</span>
                </div>
                <div class="fx-legend-right">
                    <span class="fx-legend-val">{html.escape(row['Formatted'])}</span>
                    <span class="fx-legend-pct">{row['Share']:.1f}%</span>
                </div>
            </div>
            """
        )
    legend_parts.append("</div>")
    st.html("".join(legend_parts))


def render_chart_trend(
    df: pd.DataFrame,
    theme: dict[str, str],
    symbol: str,
    granularity: str = "Monthly",
) -> None:
    """Interactive smooth area chart for expense spending trends."""
    trend = spending_trend(df, granularity=granularity)
    if trend.empty:
        render_empty_state(
            "calendar",
            "No spending trend yet",
            "Record expenses across multiple dates to visualize spending patterns.",
            theme,
        )
        return

    tr = trend.copy()
    tr["Formatted"] = tr["Amount"].apply(lambda v: format_currency(v, symbol))

    gradient = alt.Gradient(
        gradient="linear",
        stops=[
            alt.GradientStop(color=theme["primary"], offset=0),
            alt.GradientStop(color="rgba(99, 91, 255, 0.02)", offset=1),
        ],
        x1=1, x2=1, y1=0, y2=1,
    )

    base = alt.Chart(tr).encode(
        x=alt.X("Period:N", sort=alt.SortField("SortKey"), title=None, axis=alt.Axis(labelAngle=0, grid=False)),
        y=alt.Y("Amount:Q", title=None, axis=alt.Axis(format="~s")),
    )

    area = base.mark_area(
        interpolate="monotone",
        opacity=0.22,
        color=gradient,
        line={"color": theme["primary"], "strokeWidth": 2.4},
    )
    points = base.mark_circle(size=65, color=theme["primary"], stroke=theme["surface"], strokeWidth=2).encode(
        tooltip=[
            alt.Tooltip("Period:N", title="Period"),
            alt.Tooltip("Formatted:N", title="Expenses"),
        ]
    )

    chart = (area + points).properties(height=235)
    st.altair_chart(_base_chart_config(chart, theme), width="stretch", theme=None)


def _dismiss_modal() -> None:
    st.session_state.open_tx_modal = False
    st.session_state.modal_edit_index = None


@st.dialog("Transaction", width="medium", on_dismiss=_dismiss_modal)
def transaction_modal() -> None:
    """Modern modal for adding a new transaction or editing/deleting an existing one."""
    settings = st.session_state.settings
    df = st.session_state.data
    symbol = settings.get("currency", "₹")
    edit_idx = st.session_state.get("modal_edit_index")
    is_edit = edit_idx is not None and edit_idx in df.index
    nonce = st.session_state.get("modal_nonce", 0)

    if is_edit:
        row = df.loc[edit_idx]
        default_type = str(row.get("Type", "Expense"))
        default_amount = float(row.get("Amount", 0.0))
        default_desc = str(row.get("Description", ""))
        default_cat = str(row.get("Category", "Others"))
        default_date = row["Date"].date() if pd.notna(row["Date"]) else date.today()
        default_method = str(row.get("Payment Method", "UPI"))
        if default_method not in PAYMENT_METHODS:
            default_method = PAYMENT_METHODS[0]
        default_notes = str(row.get("Notes", ""))
        st.caption("Update or remove this transaction record.")
    else:
        default_type = st.session_state.get("modal_default_type", "Expense")
        default_amount = 0.0
        default_desc = ""
        default_cat = None
        default_date = date.today()
        default_method = PAYMENT_METHODS[0]
        default_notes = ""
        st.caption("Record a new income or expense entry.")

    tx_type = st.segmented_control(
        "Transaction Type",
        options=["Expense", "Income"],
        default=default_type,
        selection_mode="single",
        key=f"modal_tx_type_{nonce}",
        width="stretch",
    ) or default_type

    cat_options = (
        get_income_categories(settings)
        if tx_type == "Income"
        else get_expense_categories(settings)
    )
    if default_cat and default_cat not in cat_options:
        cat_options = cat_options + [default_cat]
    cat_index = cat_options.index(default_cat) if default_cat in cat_options else 0

    c1, c2 = st.columns(2)
    with c1:
        amount = st.number_input(
            f"Amount ({symbol})",
            min_value=0.0,
            value=default_amount,
            step=100.0,
            format="%.2f",
            key=f"modal_amount_{nonce}",
        )
    with c2:
        tx_date = st.date_input("Date", value=default_date, key=f"modal_date_{nonce}")

    description = st.text_input(
        "Description",
        value=default_desc,
        placeholder="e.g., Grocery run, Monthly salary, Uber ride",
        key=f"modal_desc_{nonce}",
    )

    c3, c4 = st.columns(2)
    with c3:
        category = st.selectbox("Category", cat_options, index=cat_index, key=f"modal_cat_{nonce}")
    with c4:
        method = st.selectbox(
            "Payment Method",
            PAYMENT_METHODS,
            index=PAYMENT_METHODS.index(default_method),
            key=f"modal_method_{nonce}",
        )

    notes = st.text_area(
        "Notes (optional)",
        value=default_notes,
        placeholder="Add any extra context, receipt reference, or memo…",
        height=76,
        key=f"modal_notes_{nonce}",
    )

    st.divider()
    if is_edit:
        b1, b2, b3 = st.columns([1.2, 1.0, 1.0])
        save_clicked = b1.button("Save Changes", type="primary", width="stretch", icon=":material/check:")
        delete_clicked = b2.button("Delete", type="secondary", width="stretch", icon=":material/delete:")
        cancel_clicked = b3.button("Cancel", type="tertiary", width="stretch")
    else:
        b1, b2 = st.columns([1.5, 1.0])
        save_clicked = b1.button(
            f"Add {tx_type}",
            type="primary",
            width="stretch",
            icon=":material/add:",
        )
        delete_clicked = False
        cancel_clicked = b2.button("Cancel", type="tertiary", width="stretch")

    if cancel_clicked:
        st.session_state.open_tx_modal = False
        st.session_state.modal_edit_index = None
        st.rerun()

    if delete_clicked and is_edit:
        st.session_state.data = df.drop(edit_idx).reset_index(drop=True)
        save_data(st.session_state.data)
        st.session_state.open_tx_modal = False
        st.session_state.modal_edit_index = None
        st.toast("Transaction deleted.", icon=":material/delete:")
        st.rerun()

    if save_clicked:
        if amount <= 0:
            st.error("Please enter an amount greater than 0.")
            return
        clean_desc = description.strip() or category
        new_values = {
            "Date": pd.to_datetime(tx_date),
            "Amount": float(amount),
            "Category": category,
            "Description": clean_desc,
            "Type": tx_type,
            "Payment Method": method,
            "Notes": notes.strip(),
        }
        if is_edit:
            updated = df.copy()
            for col, val in new_values.items():
                updated.loc[edit_idx, col] = val
            st.session_state.data = updated
            msg = f"Updated {clean_desc} ({format_currency(amount, symbol)})."
        else:
            new_row = pd.DataFrame([new_values])
            st.session_state.data = pd.concat([df, new_row], ignore_index=True)
            msg = f"Added {tx_type.lower()}: {clean_desc} ({format_currency(amount, symbol)})."

        save_data(st.session_state.data)
        st.session_state.open_tx_modal = False
        st.session_state.modal_edit_index = None
        st.toast(msg, icon=":material/check_circle:")
        st.rerun()
