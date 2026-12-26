
# cspell:ignore selectbox

import streamlit as st
import pandas as pd
import os
from datetime import date

st.set_page_config(page_title="Expense Tracker", layout="wide")

FILE_NAME = "expenses.csv"
CATEGORIES = ["Food", "Travel", "Shopping", "Bills", "Health", "Others"]
REQUIRED_COLUMNS = ["Date", "Amount", "Category", "Description"]

# load/store
def load_data():
    if not os.path.exists(FILE_NAME):
        return pd.DataFrame(columns=REQUIRED_COLUMNS)
    df = pd.read_csv(FILE_NAME)
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce").fillna(0.0)
    return df

def save_data(df):
    df.to_csv(FILE_NAME, index=False)

# session state
if "data" not in st.session_state:
    st.session_state.data = load_data()

    st.session_state.data["Date"] = pd.to_datetime(
        st.session_state.data["Date"], errors="coerce"
    )

if "monthly_budget" not in st.session_state:
    st.session_state.monthly_budget = 0.0

df = st.session_state.data

# sidebar
st.sidebar.title("Expense Manager")
menu = st.sidebar.radio(
    "Navigation",
    ["Add Expense", "Update/Delete", "Filter Data", "Insight", "Budget Tracker", "Upload/Download"]
)
st.title("Smart Expense Tracker")

if menu == "Add Expense":
    st.subheader("Add new expense")

    with st.form("add_form", clear_on_submit=True):
        col1, col2 = st.columns(2)

        with col1:
            date_input = st.date_input("Date")
            amount = st.number_input("Amount", min_value=0.0)

        with col2:
            category = st.selectbox("Category", CATEGORIES)

        description = st.text_input("Description")

        if st.form_submit_button("Add Expense"):
            new_row = pd.DataFrame([[
                pd.to_datetime(date_input),
                amount,
                category,
                description
            ]], columns=["Date", "Amount", "Category", "Description"])

            st.session_state.data = pd.concat(
                [df, new_row], ignore_index=True
            )
            save_data(st.session_state.data)
            st.success("Expense added successfully!")
            st.rerun()

    df_display = df.copy()
    df_display["Date"] = df_display["Date"].dt.date
    st.dataframe(df_display, width="stretch")

elif menu == "Update/Delete":
    st.subheader("Manage Expenses")

    if df.empty:
        st.warning("No data available")
    else:
        if "selected_index" not in st.session_state:
            st.session_state.selected_index = None

        if (
            st.session_state.selected_index is not None
            and st.session_state.selected_index not in df.index
        ):
            st.session_state.selected_index = None

        st.write("Select an expense to update or delete:")
        st.caption("Click on a row to select it for update or deletion.")

        if st.session_state.selected_index is not None:
            row = df.loc[st.session_state.selected_index]

            col1, col2 = st.columns(2)

            with col1:
                edit_date = st.date_input("Edit date", row["Date"].date())
                edit_amount = st.number_input(
                    "Edit Amount", min_value=0.0, value=float(row["Amount"])
                )

            with col2:
                cat_index = (
                    CATEGORIES.index(row["Category"])
                    if row["Category"] in CATEGORIES
                    else len(CATEGORIES) - 1
                )
                edit_cat = st.selectbox(
                    "Edit Category",
                    CATEGORIES,
                    index=cat_index
                )
                desc_val = "" if pd.isna(row["Description"]) else str(row["Description"])
                edit_desc = st.text_input("Description", desc_val)

            c1, c2 = st.columns(2)

            if c1.button("Update"):
                st.session_state.data.loc[st.session_state.selected_index] = [
                    pd.to_datetime(edit_date),
                    edit_amount,
                    edit_cat,
                    edit_desc
                ]
                save_data(st.session_state.data)
                st.session_state.selected_index = None
                st.success("Expense updated successfully!")
                st.rerun()

            if c2.button("Delete"):
                st.session_state.data = df.drop(
                    st.session_state.selected_index
                ).reset_index(drop=True)
                save_data(st.session_state.data)
                st.session_state.selected_index = None
                st.success("Expense deleted successfully!")
                st.rerun()

        else:
            st.info("Select a row to update or delete an expense.")

        df_display = df.copy()
        df_display["Date"] = df_display["Date"].dt.date
        df_display.insert(0, "Select", False)

        if st.session_state.selected_index is not None:
            df_display.loc[st.session_state.selected_index, "Select"] = True

        def handle_select():
            changes = st.session_state.editor["edited_rows"]
            for idx, val in changes.items():
                if val.get("Select"):
                    st.session_state.selected_index = int(idx)

        st.data_editor(
            df_display,
            key="editor",
            on_change=handle_select,
            disabled=[c for c in df_display.columns if c != "Select"],
            width="stretch"
        )

elif menu == "Filter Data":
    st.subheader("Filter your expenses")
    if df.empty:
        st.warning("No data available")
    else:
        valid_df = df.dropna(subset=["Date"]).copy()
        valid_df["Date"] = pd.to_datetime(valid_df["Date"])

        if valid_df.empty:
            st.warning("No expenses with valid dates available.")
        else:
            c1, c2 = st.columns(2)

            start = pd.to_datetime(c1.date_input("Start Date", valid_df["Date"].min().date()))
            end = pd.to_datetime(c2.date_input("End Date", valid_df["Date"].max().date()))

            categories = st.multiselect(
                "Category",
                valid_df["Category"].unique(),
                default=list(valid_df["Category"].unique())
            )

            filtered = valid_df[
                (valid_df["Date"] >= start) &
                (valid_df["Date"] <= end) &
                (valid_df["Category"].isin(categories))
            ]

            filtered_display = filtered.copy()
            filtered_display["Date"] = filtered_display["Date"].dt.date

            st.dataframe(filtered_display, width="stretch")

elif menu == "Insight":
    st.subheader("Expense Insights")

    if df.empty:
        st.warning("No data available")
    else:
        total_spent = df["Amount"].sum()
        avg_spent = df["Amount"].mean()
        max_spent = df["Amount"].max()
        category_totals = (
            df.groupby("Category")["Amount"].sum().sort_values(ascending=False)
        )
        top_category = category_totals.index[0]

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Spent", f"{total_spent:,.2f}")
        m2.metric("Average Expense", f"{avg_spent:,.2f}")
        m3.metric("Highest Expense", f"{max_spent:,.2f}")
        m4.metric("Top Category", str(top_category))

        c1, c2 = st.columns(2)

        with c1:
            st.markdown("#### Spending by Category")
            st.bar_chart(category_totals)

        with c2:
            st.markdown("#### Spending Over Time")
            dated_df = df.dropna(subset=["Date"]).copy()
            if dated_df.empty:
                st.info("No valid dates available for trend chart.")
            else:
                dated_df["Month"] = dated_df["Date"].dt.to_period("M").astype(str)
                if dated_df["Month"].nunique() > 1:
                    trend = dated_df.groupby("Month")["Amount"].sum().sort_index()
                else:
                    trend = dated_df.groupby(dated_df["Date"].dt.date)["Amount"].sum().sort_index()
                st.line_chart(trend)

        st.markdown("#### Category Summary")
        summary_df = category_totals.reset_index()
        summary_df.columns = ["Category", "Total Amount"]
        summary_df["Share (%)"] = (
            summary_df["Total Amount"] / total_spent * 100
            if total_spent > 0
            else 0.0
        ).round(2)
        st.dataframe(summary_df, width="stretch", hide_index=True)

elif menu == "Budget Tracker":
    st.subheader("Budget Tracker")

    budget = st.number_input(
        "Monthly Budget",
        min_value=0.0,
        value=float(st.session_state.monthly_budget),
        step=500.0
    )
    st.session_state.monthly_budget = budget

    dated_df = df.dropna(subset=["Date"]).copy()
    current_month = date.today().strftime("%Y-%m")
    available_months = (
        sorted(dated_df["Date"].dt.to_period("M").astype(str).unique(), reverse=True)
        if not dated_df.empty
        else []
    )
    if current_month not in available_months:
        available_months.insert(0, current_month)

    selected_month = st.selectbox("Select Month", available_months)

    if not dated_df.empty:
        month_df = dated_df[
            dated_df["Date"].dt.to_period("M").astype(str) == selected_month
        ]
    else:
        month_df = pd.DataFrame(columns=REQUIRED_COLUMNS)

    spent = float(month_df["Amount"].sum()) if not month_df.empty else 0.0
    remaining = budget - spent

    m1, m2, m3 = st.columns(3)
    m1.metric("Monthly Budget", f"{budget:,.2f}")
    m2.metric("Spent", f"{spent:,.2f}")
    m3.metric("Remaining", f"{remaining:,.2f}")

    if budget > 0:
        pct = spent / budget
        st.progress(min(pct, 1.0), text=f"{pct * 100:.1f}% of budget used")
        if spent > budget:
            st.error(f"Budget exceeded by {spent - budget:,.2f}!")
        elif pct >= 0.8:
            st.warning("You have used 80% or more of your monthly budget.")
        else:
            st.success(f"You are within budget with {remaining:,.2f} remaining.")
    else:
        st.info("Set a monthly budget above to track your spending.")

    if not month_df.empty:
        st.markdown(f"#### Expenses for {selected_month}")
        month_display = month_df.copy()
        month_display["Date"] = month_display["Date"].dt.date
        st.dataframe(month_display, width="stretch")
    else:
        st.info(f"No expenses recorded for {selected_month}.")

elif menu == "Upload/Download":
    st.subheader("Upload / Download Data")

    st.markdown("#### Download Expenses")
    export_df = df.copy()
    if not export_df.empty:
        export_df["Date"] = export_df["Date"].dt.strftime("%Y-%m-%d")
    csv_data = export_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Expenses as CSV",
        data=csv_data,
        file_name="expenses.csv",
        mime="text/csv",
        disabled=df.empty
    )
    if df.empty:
        st.info("No expenses available to download yet.")

    st.divider()

    st.markdown("#### Upload Expenses CSV")
    st.caption("CSV must contain columns: Date, Amount, Category, Description")
    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])

    if uploaded_file is not None:
        try:
            uploaded_df = pd.read_csv(uploaded_file)
        except Exception as exc:
            st.error(f"Could not read CSV file: {exc}")
        else:
            missing_cols = [c for c in REQUIRED_COLUMNS if c not in uploaded_df.columns]
            if missing_cols:
                st.error(f"Missing required column(s): {', '.join(missing_cols)}")
            else:
                uploaded_df = uploaded_df[REQUIRED_COLUMNS].copy()
                uploaded_df["Date"] = pd.to_datetime(uploaded_df["Date"], errors="coerce")
                uploaded_df["Amount"] = pd.to_numeric(uploaded_df["Amount"], errors="coerce")

                invalid_rows = uploaded_df["Date"].isna() | uploaded_df["Amount"].isna()
                if invalid_rows.any():
                    st.warning(
                        f"{int(invalid_rows.sum())} row(s) have invalid Date or Amount and will be skipped."
                    )
                    uploaded_df = uploaded_df[~invalid_rows].reset_index(drop=True)

                if uploaded_df.empty:
                    st.warning("No valid rows found in the uploaded CSV.")
                else:
                    preview_df = uploaded_df.copy()
                    preview_df["Date"] = preview_df["Date"].dt.date
                    st.dataframe(preview_df, width="stretch")

                    mode = st.radio(
                        "Import mode",
                        ["Append to existing data", "Replace existing data"],
                        horizontal=True
                    )

                    if st.button("Import CSV"):
                        if mode == "Append to existing data":
                            st.session_state.data = pd.concat(
                                [df, uploaded_df], ignore_index=True
                            )
                        else:
                            st.session_state.data = uploaded_df.reset_index(drop=True)
                        save_data(st.session_state.data)
                        st.session_state.selected_index = None
                        st.success(f"Imported {len(uploaded_df)} expense(s) successfully!")
                        st.rerun()