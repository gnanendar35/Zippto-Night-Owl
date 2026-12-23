
import sqlite3

DB_PATH = "outputs/zippto_night_owl.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("=" * 60)
print("DATABASE SCHEMA INSPECTION")
print("=" * 60)

# Inspect tables and views
cursor.execute("""
SELECT type, name, sql
FROM sqlite_master
WHERE type IN ('table', 'view')
ORDER BY type, name
""")

for item in cursor.fetchall():
    print("\nTYPE:", item[0])
    print("NAME:", item[1])
    print("SQL:", item[2])

# Inspect indexes on the underlying orders table
print("\n" + "=" * 60)
print("ORDERS TABLE INDEXES")
print("=" * 60)

cursor.execute("PRAGMA index_list('orders')")

for index in cursor.fetchall():
    print(index)

print("\nORDERS TABLE COLUMNS")

cursor.execute("PRAGMA table_info('orders')")

for column in cursor.fetchall():
    print(column)

conn.close()

print("\nSCHEMA INSPECTION COMPLETED")
