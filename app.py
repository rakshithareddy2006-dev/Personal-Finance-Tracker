
import streamlit as st
import pandas as pd
import csv
from datetime import date, datetime
import os
st.set_page_config(
    page_title="Personal Finance Tracker",
    page_icon="💰",
    layout="wide"
)
st.title("💰 Personal Finance Tracker")
st.write("Manage your income and expenses in one place.")
FILE_NAME = "transactions.txt"
# ---------------- LOAD TRANSACTIONS ----------------
def load_transactions():
    transactions = []
    if not os.path.exists(FILE_NAME):
        return transactions
    try:
        with open(FILE_NAME, "r", newline="") as file:
            reader = csv.reader(file)
            for row in reader:
                if len(row) not in [4, 5]:
                    continue
                try:
                    transaction_type = row[0].strip()
                    description = row[1].strip()
                    amount = float(row[2])
                    category = row[3].strip()
                    if (
                        transaction_type not in ["Income", "Expense"]
                        or amount <= 0
                        or not description
                        or not category
                    ):
                        continue
                    if len(row) == 5:
                        transaction_date = row[4]
                    else:
                        transaction_date = date.today().isoformat()
                    datetime.strptime(
                        transaction_date, "%Y-%m-%d"
                    )
                    transactions.append({
                        "Date": transaction_date,
                        "Type": transaction_type,
                        "Description": description,
                        "Amount": amount,
                        "Category": category
                    })
                except (ValueError, TypeError):
                    continue
    except OSError:
        st.error("Unable to read transactions.txt.")
    return transactions
# ---------------- SAVE TRANSACTION ----------------
def save_transaction(transaction):
    try:
        with open(FILE_NAME, "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([
                transaction["Type"],
                transaction["Description"],
                transaction["Amount"],
                transaction["Category"],
                transaction["Date"]
            ])
        return True
    except OSError:
        st.error("Unable to save transaction.")
        return False
# ---------------- LOAD DATA ----------------
transactions = load_transactions()
df = pd.DataFrame(transactions)
# ---------------- CALCULATE TOTALS ----------------
if not df.empty:
    total_income = df.loc[
        df["Type"] == "Income", "Amount"
    ].sum()
    total_expense = df.loc[
        df["Type"] == "Expense", "Amount"
    ].sum()
else:
    total_income = 0
    total_expense = 0
balance = total_income - total_expense
# ---------------- DISPLAY SUMMARY ----------------
st.subheader("📊 Financial Summary")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric(
        "Total Income",
        f"₹{total_income:,.2f}"
    )
with col2:
    st.metric(
        "Total Expenses",
        f"₹{total_expense:,.2f}"
    )
with col3:
    st.metric(
        "Available Balance",
        f"₹{balance:,.2f}"
    )
# ---------------- EXPENSEs ----------------
st.subheader("📊 Expense Breakdown")
if not df.empty:
    expense_df = df[df["Type"] == "Expense"].copy()
    if not expense_df.empty:
        expense_df["Category"] = (
            expense_df["Category"].str.strip().str.title()
        )
        category_totals = (
            expense_df.groupby("Category")["Amount"]
            .sum()
            .reset_index()
        )
        st.bar_chart(
            category_totals,
            x="Category",
            y="Amount"
        )
    else:
        st.info("No expenses available.")
else:
    st.info("No transactions available.")
# ---------------- TRANSACTION HISTORY ----------------
st.subheader("📋 Transaction History")
if not df.empty:
    filter_type = st.selectbox(
        "Filter by Transaction Type",
        ["All", "Income", "Expense"]
    )
    if filter_type == "All":
        filtered_df = df.copy()
    else:
        filtered_df = df[
            df["Type"] == filter_type
        ]
    display_df = filtered_df.copy()
    display_df["Amount"] = display_df["Amount"].apply(
        lambda x: f"₹{x:,.2f}"
    )
    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )
else:
    st.info("No transactions found yet.")
# ---------------- ADD NEW TRANSACTION ----------------
st.subheader("➕ Add New Transaction")
with st.form("transaction_form", clear_on_submit=True):
    transaction_type = st.selectbox(
        "Transaction Type",
        ["Income", "Expense"]
    )
    description = st.text_input(
        "Description",
        placeholder="Example: Salary or Lunch"
    )
    amount = st.number_input(
        "Amount (₹)",
        min_value=0.0,
        step=100.0
    )
    category = st.text_input(
        "Category",
        placeholder="Example: Job, Food, Travel"
    )
    transaction_date = st.date_input(
        "Transaction Date",
        value=date.today()
    )
    submitted = st.form_submit_button(
        "Add Transaction",
        use_container_width=True
    )
# ---------------- SAVE ----------------
if submitted:
    if not description.strip():
        st.error("Please enter a description.")
    elif not category.strip():
        st.error("Please enter a category.")
    elif amount <= 0:
        st.error("Amount must be greater than zero.")
    else:
        new_transaction = {
            "Type": transaction_type,
            "Description": description.strip(),
            "Amount": amount,
            "Category": category.strip(),
            "Date": transaction_date.isoformat()
        }
        if save_transaction(new_transaction):
            st.success("Transaction added successfully!")
            st.rerun()
st.divider()
st.caption(
    "Personal Finance Tracker | Built with Python and Streamlit"
)