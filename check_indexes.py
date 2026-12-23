
import sqlite3

DB_PATH = "outputs/zippto_night_owl.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

print("=" * 60)
print("DATABASE INDEX DIAGNOSTICS")
print("=" * 60)

for table in ["refunds", "business_orders", "delivered_orders"]:
    print(f"\nINDEXES: {table}")

    try:
        cursor.execute(f"PRAGMA index_list('{table}')")
        indexes = cursor.fetchall()

        if indexes:
            for index in indexes:
                print(index)
        else:
            print("No indexes found")

    except sqlite3.Error as error:
        print("ERROR:", error)

print("\n" + "=" * 60)
print("QUERY 8 EXECUTION PLAN")
print("=" * 60)

query = """
SELECT
    r.city,
    COUNT(*) AS total_refunds,
    ROUND(SUM(o.gmv), 2) AS associated_order_gmv
FROM refunds r
LEFT JOIN delivered_orders o
    ON r.original_order_id = o.order_id
WHERE r.is_test = 0
GROUP BY r.city
ORDER BY total_refunds DESC;
"""

cursor.execute("EXPLAIN QUERY PLAN " + query)

for row in cursor.fetchall():
    print(row)

conn.close()

print("\nDIAGNOSTICS COMPLETED")
