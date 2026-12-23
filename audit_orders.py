
import csv
from collections import Counter, defaultdict

FILE_PATH = "data/raw/orders.csv"

with open(FILE_PATH, "r", encoding="utf-8-sig", newline="") as f:
    orders = list(csv.DictReader(f))

print("=" * 55)
print("       ZIPTO NIGHT OWL - ORDER AUDIT")
print("=" * 55)

# 1. Order statuses
print("\n1. ORDER STATUS COUNTS")
for status, count in Counter(
    row["status"] for row in orders
).items():
    print(status, ":", count)

# 2. Duplicate order IDs
print("\n2. DUPLICATE ORDER IDs")

order_counts = Counter(row["order_id"] for row in orders)

duplicate_ids = {
    order_id: count
    for order_id, count in order_counts.items()
    if count > 1
}

print("Unique duplicate order IDs:", len(duplicate_ids))
print("Rows belonging to duplicate IDs:",
      sum(duplicate_ids.values()))

print("\nSample duplicate IDs:")
for order_id, count in list(duplicate_ids.items())[:10]:
    print(order_id, ":", count, "rows")

# 3. City spellings
print("\n3. CITY VARIATIONS")

cities = Counter(row["city"] for row in orders)

for city, count in cities.most_common():
    print(city, ":", count)

# 4. Test orders
print("\n4. TEST ORDER COUNTS")

for value, count in Counter(
    row["is_test"] for row in orders
).items():
    print(value, ":", count)

# 5. Timestamp formats
print("\n5. TIMESTAMP FORMATS")

timestamp_types = Counter()

for row in orders:
    timestamp = row["created_at"]

    if timestamp.endswith("Z"):
        timestamp_types["UTC (Z suffix)"] += 1
    elif "+" in timestamp or (
        "T" in timestamp and "-" in timestamp[10:]
    ):
        timestamp_types["Timezone offset"] += 1
    else:
        timestamp_types["No timezone suffix"] += 1

for name, count in timestamp_types.items():
    print(name, ":", count)

# 6. Refund and negative GMV records
print("\n6. REFUND ANALYSIS")

refund_count = 0
negative_gmv_count = 0

for row in orders:
    if row["status"] == "REFUNDED":
        refund_count += 1

    if float(row["gmv"] or 0) < 0:
        negative_gmv_count += 1

print("Refund status rows:", refund_count)
print("Negative GMV rows:", negative_gmv_count)

# 7. Missing delivery minutes by status
print("\n7. MISSING DELIVERY MINUTES")

missing_by_status = defaultdict(int)

for row in orders:
    if row["delivered_minutes"].strip() == "":
        missing_by_status[row["status"]] += 1

for status, count in missing_by_status.items():
    print(status, ":", count)

print("\n" + "=" * 55)
print("ORDER AUDIT COMPLETED")
print("=" * 55)
