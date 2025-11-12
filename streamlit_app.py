import streamlit as st
import pandas as pd
import uuid
import os
from datetime import datetime

# -----------------------------
# Storage Helpers
# -----------------------------
TRANSACTION_FILE = "transactions.csv"
ACCOUNT_FILE = "accounts.csv"

def load_transactions():
    if not os.path.exists(TRANSACTION_FILE):
        return pd.DataFrame(columns=[
            "id", "timestamp", "type", "amount", "category",
            "from_account", "to_account", "note"
        ])
    return pd.read_csv(TRANSACTION_FILE)

def save_transactions(df):
    df.to_csv(TRANSACTION_FILE, index=False)

def load_accounts():
    if not os.path.exists(ACCOUNT_FILE):
        df = pd.DataFrame({"account": ["Wallet", "Stash", "Bank"]})
        df.to_csv(ACCOUNT_FILE, index=False)
        return df
    return pd.read_csv(ACCOUNT_FILE)

def save_accounts(df):
    df.to_csv(ACCOUNT_FILE, index=False)

# -----------------------------
# Core
# -----------------------------
st.set_page_config(page_title="Budget Manager", layout="wide")

transactions = load_transactions()
accounts = load_accounts()

st.title("💸 Budget Manager — Improved UI + Account Control + Audit Logs")

# -----------------------------
# Compute Balances
# -----------------------------
def compute_balances():
    balances = {acc: 0 for acc in accounts["account"]}
    for _, t in transactions.iterrows():

        if t["type"] == "income":
            balances[t["to_account"]] += t["amount"]

        elif t["type"] == "expense":
            balances[t["from_account"]] -= t["amount"]

        elif t["type"] == "transfer":
            balances[t["from_account"]] -= t["amount"]
            balances[t["to_account"]] += t["amount"]

    return balances

balances = compute_balances()

# -----------------------------
# SIDEBAR Settings
# -----------------------------
st.sidebar.header("⚙️ Settings")

monthly_budget = st.sidebar.number_input(
    "Monthly Budget (£)", min_value=0.0, value=1000.0
)

# Add Account
new_account = st.sidebar.text_input("Add New Account")
if st.sidebar.button("➕ Add Account") and new_account.strip():
    accounts.loc[len(accounts)] = [new_account.strip()]
    save_accounts(accounts)
    st.sidebar.success("Account Added!")
    st.rerun()

# Delete Account
st.sidebar.subheader("🗑️ Delete Account")
del_acc = st.sidebar.selectbox("Select Account", accounts["account"])

if st.sidebar.button("Delete This Account"):

    if balances[del_acc] != 0:
        st.sidebar.error("❌ Cannot delete an account with non-zero balance!")
    else:
        accounts = accounts[accounts["account"] != del_acc]
        save_accounts(accounts)
        st.sidebar.success("Account removed.")
        st.rerun()

# -----------------------------
# Balances Section
# -----------------------------
st.subheader("🏦 Account Balances")

cols = st.columns(3)
card_style = """
background-color: #1e293b; 
padding: 20px;
border-radius: 12px;
color: white;
"""

for i, acc in enumerate(accounts["account"]):
    with cols[i % 3]:
        st.markdown(
            f"""
            <div style="{card_style}">
                <h3>{acc}</h3>
                <h2>£{balances[acc]:.2f}</h2>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.divider()

# -----------------------------
# TABS: Income / Expense / Transfer / Audit Logs
# -----------------------------
tab1, tab2, tab3, tab4 = st.tabs([
    "➕ Income", "➖ Expense", "🔁 Transfer", "📜 Audit Logs"
])

# -----------------------------
# Income Tab
# -----------------------------
with tab1:
    st.header("Add Income")

    with st.form("income_form"):
        amt = st.number_input("Amount", min_value=0.0)
        to_acc = st.selectbox("Deposit To", accounts["account"])
        cat = st.text_input("Category (e.g. Salary)")
        note = st.text_area("Notes")
        submit = st.form_submit_button("Add Income")

    if submit:
        new = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now(),
            "type": "income",
            "amount": amt,
            "category": cat,
            "from_account": None,
            "to_account": to_acc,
            "note": note
        }
        transactions = pd.concat([transactions, pd.DataFrame([new])], ignore_index=True)
        save_transactions(transactions)
        st.success("Income added!")
        st.rerun()

# -----------------------------
# Expense Tab
# -----------------------------
with tab2:
    st.header("Add Expense")

    with st.form("expense_form"):
        amt = st.number_input("Amount", min_value=0.0)
        from_acc = st.selectbox("Pay From", accounts["account"])
        cat = st.text_input("Category (e.g. Food)")
        note = st.text_area("Notes")
        submit = st.form_submit_button("Add Expense")

    if submit:
        new = {
            "id": str(uuid.uuid4()),
            "timestamp": datetime.now(),
            "type": "expense",
            "amount": amt,
            "category": cat,
            "from_account": from_acc,
            "to_account": None,
            "note": note
        }
        transactions = pd.concat([transactions, pd.DataFrame([new])], ignore_index=True)
        save_transactions(transactions)
        st.success("Expense added!")
        st.rerun()

# -----------------------------
# Transfer Tab
# -----------------------------
with tab3:
    st.header("Transfer Between Accounts")

    with st.form("transfer_form"):
        from_acc = st.selectbox("From", accounts["account"])
        to_acc = st.selectbox("To", accounts["account"])
        amt = st.number_input("Amount", min_value=0.0)
        note = st.text_area("Notes")
        submit = st.form_submit_button("Transfer")

    if submit:
        if from_acc == to_acc:
            st.error("❌ Cannot transfer to the same account.")
        else:
            new = {
                "id": str(uuid.uuid4()),
                "timestamp": datetime.now(),
                "type": "transfer",
                "amount": amt,
                "category": "Transfer",
                "from_account": from_acc,
                "to_account": to_acc,
                "note": note
            }
            transactions = pd.concat([transactions, pd.DataFrame([new])], ignore_index=True)
            save_transactions(transactions)
            st.success("Transfer completed!")
            st.rerun()

# -----------------------------
# AUDIT LOGS TAB
# -----------------------------
with tab4:
    st.header("Audit Logs — Edit or Delete Any Entry")

    if len(transactions) == 0:
        st.info("No transactions yet.")
    else:
        selected_id = st.selectbox(
            "Pick a transaction to edit",
            transactions["id"]
        )

        row = transactions[transactions["id"] == selected_id].iloc[0]

        st.write("### Current Entry")
        st.json(row.to_dict())

        st.write("---")

        st.write("### Edit Entry")
        with st.form("edit_form"):
            new_amt = st.number_input("Amount", min_value=0.0, value=row["amount"])
            new_cat = st.text_input("Category", value=row["category"])
            new_note = st.text_area("Notes", value=row["note"])

            new_from = st.selectbox(
                "From Account",
                [None] + list(accounts["account"]),
                index=(accounts["account"].tolist().index(row["from_account"])
                       if pd.notna(row["from_account"]) else 0)
            )

            new_to = st.selectbox(
                "To Account",
                [None] + list(accounts["account"]),
                index=(accounts["account"].tolist().index(row["to_account"])
                       if pd.notna(row["to_account"]) else 0)
            )

            update = st.form_submit_button("Save Changes")

        if update:
            idx = transactions.index[transactions["id"] == selected_id][0]
            transactions.loc[idx, "amount"] = new_amt
            transactions.loc[idx, "category"] = new_cat
            transactions.loc[idx, "note"] = new_note
            transactions.loc[idx, "from_account"] = new_from
            transactions.loc[idx, "to_account"] = new_to
            save_transactions(transactions)
            st.success("Updated!")
            st.rerun()

        if st.button("🗑️ Delete This Transaction"):
            transactions = transactions[transactions["id"] != selected_id]
            save_transactions(transactions)
            st.success("Deleted!")
            st.rerun()

st.divider()

# -----------------------------
# Monthly Budget Progress
# -----------------------------
st.subheader("📅 Monthly Budget Progress")

df_expenses = transactions[transactions["type"] == "expense"]
monthly_spent = df_expenses["amount"].sum()

st.metric("Spent This Month", f"£{monthly_spent:.2f}")
st.progress(min(monthly_spent / monthly_budget, 1.0))

# -----------------------------
# Transaction Table
# -----------------------------
st.subheader("📜 All Transactions")
st.dataframe(
    transactions.sort_values("timestamp", ascending=False),
    use_container_width=True
)
