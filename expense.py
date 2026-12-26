
# cspell:ignore selectbox

import streamlit as st
import pandas as pd
import os
from datetime import date

st.set_page_config(page_title="Expense Tracker", layout="wide")

FILE_NAME = "expenses.csv"

# load/store
def load_data():
    if not os.path.exists(FILE_NAME):
        return pd.DataFrame(columns=["Date", "Amount", "Category", "Description"])
    df = pd.read_csv(FILE_NAME)
    df["Date"] = pd.to_datetime(df["Date"])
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
            category = st.selectbox(
                "Category",
                ["Food", "Travel", "Bills", "Health", "Others"]
            )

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
    st.dataframe(df_display, use_container_width=True)

elif menu == "Update/Delete":
    st.subheader("Manage Expenses")

    if df.empty:
        st.warning("No data available")
    else:
        if "selected_index" not in st.session_state:
            st.session_state.selected_index = None

        st.write("Select an expense to update or delete:")
        st.caption("Click on a row to select it for update or deletion.")

        if st.session_state.selected_index is not None:
            row = df.loc[st.session_state.selected_index]

            col1, col2 = st.columns(2)

            with col1:
                edit_date = st.date_input("Edit date", row["Date"].date())
                edit_amount = st.number_input(
                    "Edit Amount", value=float(row["Amount"])
                )

            with col2:
                edit_cat = st.selectbox(
                    "Edit Category",
                    ["Food", "Travel", "Shopping", "Bills", "Health", "Others"],
                    index=["Food", "Travel", "Shopping", "Bills", "Health", "Others"].index(row["Category"])
                )
                edit_desc = st.text_input("Description", row["Description"])

            c1, c2 = st.columns(2)

            if c1.button("Update"):
                st.session_state.data.loc[st.session_state.selected_index] = [
                    pd.to_datetime(edit_date),
                    edit_amount,
                    edit_cat,
                    edit_desc
                ]
                save_data(st.session_state.data)
                st.rerun()

            if c2.button("Delete"):
                st.session_state.data = df.drop(
                    st.session_state.selected_index
                ).reset_index(drop=True)
                save_data(st.session_state.data)
                st.session_state.selected_index = None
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
            disabled=[c for c in df_display.columns if c != "Select"]
        )
elif menu == "Filter Data": 
    st.subheader("Filter your expenses")
    if df.empty:
        st.warning("No data available")
    else:
        df["Date"]=pd.to_datetime(df["Date"])

        c1,c2=st.columns(2)

        start=pd.to_datetime(c1.date_input("Start Date", df["Date"].min().date()))
        end=pd.to_datetime(c2.date_input("End Date", df["Date"].max().date()))

        categories=st.multiselect("Category",df["Category"].unique(),default=df["Category"].unique())

        filtered=df[
            (df["Date"]>=start) &
            (df["Date"]<=end) &
            (df["Category"].isin(categories))
        ]

        filtered_display=filtered.copy()
        filtered_display['Date']=filtered_display["Date"].dt.date

        st.dataframe(filtered_display,use_container_width=True)