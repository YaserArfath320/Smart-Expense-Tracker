"""Smart Expense Tracker — Modern Fintech SaaS Interface."""

from __future__ import annotations

import streamlit as st

from core.data import load_data, load_settings, save_settings
from ui.components import render_brand_logo, render_profile_card, transaction_modal
from ui.pages import (
    page_analytics,
    page_budgets,
    page_categories,
    page_dashboard,
    page_settings,
    page_transactions,
)
from ui.theme import get_theme, inject_styles

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon=":material/account_balance_wallet:",
    layout="wide",
    initial_sidebar_state="expanded",
)

NAV_ITEMS = [
    ("Dashboard", ":material/space_dashboard:"),
    ("Transactions", ":material/receipt_long:"),
    ("Analytics", ":material/monitoring:"),
    ("Budgets", ":material/account_balance_wallet:"),
    ("Categories", ":material/category:"),
    ("Settings", ":material/settings:"),
]

PAGE_HANDLERS = {
    "Dashboard": page_dashboard,
    "Transactions": page_transactions,
    "Analytics": page_analytics,
    "Budgets": page_budgets,
    "Categories": page_categories,
    "Settings": page_settings,
}

# Initialize session state
if "settings" not in st.session_state:
    st.session_state.settings = load_settings()

if "data" not in st.session_state:
    st.session_state.data = load_data()

if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"

if "open_tx_modal" not in st.session_state:
    st.session_state.open_tx_modal = False

if "modal_default_type" not in st.session_state:
    st.session_state.modal_default_type = "Expense"

if "modal_edit_index" not in st.session_state:
    st.session_state.modal_edit_index = None

if "modal_nonce" not in st.session_state:
    st.session_state.modal_nonce = 0

def _on_dark_mode_toggle() -> None:
    new_val = bool(st.session_state.get("sidebar_dark_toggle", False))
    st.session_state.settings["dark_mode"] = new_val
    st.session_state["settings_dark_toggle"] = new_val
    save_settings(st.session_state.settings)


settings = st.session_state.settings
# Keep theme synced before first render of the run to prevent flicker
if "sidebar_dark_toggle" not in st.session_state:
    st.session_state["sidebar_dark_toggle"] = bool(settings.get("dark_mode", False))
theme = get_theme(bool(settings.get("dark_mode", False)))
inject_styles(theme)

# Sidebar
with st.sidebar:
    render_brand_logo()

    if st.button(
        "New Transaction",
        type="secondary",
        icon=":material/add:",
        width="stretch",
        key="sidebar_quick_add",
    ):
        st.session_state.modal_nonce = st.session_state.get("modal_nonce", 0) + 1
        st.session_state.modal_edit_index = None
        st.session_state.modal_default_type = "Expense"
        st.session_state.open_tx_modal = True
        st.rerun()

    st.html('<div class="fx-nav-label">Menu</div>')

    active_page = st.session_state.active_page
    for label, icon in NAV_ITEMS:
        is_active = active_page == label
        if st.button(
            label,
            key=f"nav_{label}",
            icon=icon,
            type="primary" if is_active else "tertiary",
            width="stretch",
        ):
            if not is_active:
                st.session_state.active_page = label
                st.rerun()

    st.divider()

    st.toggle(
        "Dark Mode",
        key="sidebar_dark_toggle",
        on_change=_on_dark_mode_toggle,
    )

    render_profile_card(
        settings.get("user_name", "Yaser"),
        f"{len(st.session_state.data)} transaction(s)",
    )

# Render active page
handler = PAGE_HANDLERS.get(st.session_state.active_page, page_dashboard)
handler(st.session_state.data, theme, settings)

# Render modal if open
if st.session_state.open_tx_modal:
    transaction_modal()
