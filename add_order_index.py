
import sqlite3

DB_PATH = "outputs/zippto_night_owl.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("ADDING ORDER ID INDEX")

cursor.execute("""
CREATE INDEX IF NOT EXISTS idx_orders_order_id
ON orders(order_id)
""")

conn.commit()

print("Index created successfully.")

print("\nVERIFYING INDEX")

cursor.execute("PRAGMA index_list('orders')")

for index in cursor.fetchall():
    print(index)

conn.close()

print("\nINDEX SETUP COMPLETED")
