
import csv
from collections import Counter, defaultdict
from datetime import datetime

FILE_PATH = "data/raw/orders.csv"

with open(FILE_PATH, "r", encoding="utf-8-sig", newline="") as f:
    orders = list(csv.DictReader(f))

print("=" * 60)
print("       CLEANING READINESS CHECK")
print("=" * 60)

# 1. Test orders by status
print("\n1. TEST ORDERS BY STATUS")

test_status = Counter(
    row["status"]
    for row in orders
    if row["is_test"].strip().lower() == "true"
)

for status, count in test_status.items():
    print(status, ":", count)

# 2. Timestamp format by source
print("\n2. TIMESTAMP FORMAT VALIDATION")

source_formats = defaultdict(Counter)

for row in orders:
    source = row["source_system"]
    timestamp = row["created_at"]

    if timestamp.endswith("Z"):
        fmt = "UTC suffix"
    else:
        fmt = "No timezone suffix"

    source_formats[source][fmt] += 1

for source, counts in source_formats.items():
    print(source, ":", dict(counts))

# 3. Refund relationship check
print("\n3. REFUND LINKAGE")

order_statuses = defaultdict(set)

for row in orders:
    order_statuses[row["order_id"]].add(row["status"])

refund_ids = {
    row["order_id"]
    for row in orders
    if row["status"] == "REFUNDED"
}

linked_refunds = sum(
    1 for order_id in refund_ids
    if "DELIVERED" in order_statuses[order_id]
)

unlinked_refunds = len(refund_ids) - linked_refunds

print("Unique refund IDs:", len(refund_ids))
print("Refunds linked to delivered IDs:", linked_refunds)
print("Refunds without delivered IDs:", unlinked_refunds)

# 4. Duplicate count after canonical normalization
print("\n4. CANONICAL ORDER COUNT")

unique_ids = len(set(row["order_id"] for row in orders))

print("Raw rows:", len(orders))
print("Unique order IDs:", unique_ids)
print("Repeated rows beyond one per ID:", len(orders) - unique_ids)

print("\nCLEANING READINESS CHECK COMPLETED")
