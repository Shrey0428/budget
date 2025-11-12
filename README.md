
# Cashflow (Streamlit, no CSS)

A simple Streamlit cashflow app using SQLite. Features:

- Multiple accounts (BANK, WALLET, STASH, etc.)
- Transactions: EXPENSE, INCOME, TRANSFER
- Budgets per category per month
- Dashboard with metrics and charts
- Filterable transaction table
- CSV export

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run streamlit_app.py
```

The database `cashflow.db` is created in the current directory by default. To store elsewhere, set `DATA_DIR` env var.
