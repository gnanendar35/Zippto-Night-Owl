
# ============================================================
# ZIPPTО NIGHT OWL - SQLITE DATABASE LOADER
# ============================================================

import sqlite3
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
SQL_DIR = BASE_DIR / "sql"
OUTPUT_DIR = BASE_DIR / "outputs"

OUTPUT_DIR.mkdir(exist_ok=True)

DB_PATH = OUTPUT_DIR / "zippto_night_owl.db"

ORDERS_FILE = DATA_DIR / "orders_cleaned.csv"
REFUNDS_FILE = DATA_DIR / "refunds_cleaned.csv"

print("=" * 60)
print("ZIPPTО NIGHT OWL - SQLITE DATABASE SETUP")
print("=" * 60)

# Load cleaned datasets
orders = pd.read_csv(ORDERS_FILE)
refunds = pd.read_csv(REFUNDS_FILE)

print("\nCSV FILES LOADED")
print("Orders:", len(orders))
print("Refunds:", len(refunds))

# Create database and import tables
with sqlite3.connect(DB_PATH) as conn:

    orders.to_sql(
        "orders",
        conn,
        if_exists="replace",
        index=False
    )

    refunds.to_sql(
        "refunds",
        conn,
        if_exists="replace",
        index=False
    )

    # Execute database setup SQL
    setup_file = SQL_DIR / "01_database_setup.sql"

    with open(setup_file, "r", encoding="utf-8") as file:
        setup_sql = file.read()

    conn.executescript(setup_sql)

    # Verify imported data
    order_count = conn.execute(
        "SELECT COUNT(*) FROM orders"
    ).fetchone()[0]

    refund_count = conn.execute(
        "SELECT COUNT(*) FROM refunds"
    ).fetchone()[0]

    unique_orders = conn.execute(
        "SELECT COUNT(DISTINCT order_id) FROM orders"
    ).fetchone()[0]

    print("\nDATABASE VALIDATION")
    print("Orders imported:", order_count)
    print("Refunds imported:", refund_count)
    print("Unique order IDs:", unique_orders)

    assert order_count == len(orders)
    assert refund_count == len(refunds)
    assert unique_orders == order_count

print("\nDATABASE CREATED SUCCESSFULLY")
print("Database location:", DB_PATH)
