
import csv
from collections import defaultdict, Counter

FILE_PATH = "data/raw/orders.csv"

with open(FILE_PATH, "r", encoding="utf-8-sig", newline="") as f:
    orders = list(csv.DictReader(f))

# Group records by order ID
grouped = defaultdict(list)

for row in orders:
    grouped[row["order_id"]].append(row)

repeated = {
    order_id: rows
    for order_id, rows in grouped.items()
    if len(rows) > 1
}

print("=" * 60)
print("       DUPLICATE ORDER ID INVESTIGATION")
print("=" * 60)

# 1. Analyze status combinations
combinations = Counter()

for order_id, rows in repeated.items():
    statuses = tuple(sorted(row["status"] for row in rows))
    combinations[statuses] += 1

print("\n1. REPEATED ORDER STATUS COMBINATIONS")

for statuses, count in combinations.most_common():
    print(statuses, ":", count)

# 2. Check identical records by status
print("\n2. EXACT DUPLICATE ROWS BY STATUS")

exact_by_status = Counter()
seen = set()

for row in orders:
    row_key = tuple(row.items())

    if row_key in seen:
        exact_by_status[row["status"]] += 1
    else:
        seen.add(row_key)

for status, count in exact_by_status.items():
    print(status, ":", count)

# 3. Show examples of repeated IDs
print("\n3. SAMPLE REPEATED ORDER IDs")

shown = 0

for order_id, rows in repeated.items():
    print("\nOrder ID:", order_id)

    for row in rows:
        print(
            "Status:", row["status"],
            "| GMV:", row["gmv"],
            "| Source:", row["source_system"]
        )

    shown += 1

    if shown == 8:
        break

# 4. Source system distribution
print("\n4. SOURCE SYSTEM COUNTS")

for source, count in Counter(
    row["source_system"] for row in orders
).items():
    print(source, ":", count)

# 5. Timestamp examples by source
print("\n5. TIMESTAMP EXAMPLES BY SOURCE")

samples = {}

for row in orders:
    source = row["source_system"]

    if source not in samples:
        samples[source] = row["created_at"]

for source, timestamp in samples.items():
    print(source, ":", timestamp)

print("\nINVESTIGATION COMPLETED")
