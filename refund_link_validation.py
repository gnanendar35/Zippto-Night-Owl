
import csv
from collections import defaultdict

FILE_PATH = "data/raw/orders.csv"

with open(FILE_PATH, "r", encoding="utf-8-sig", newline="") as f:
    orders = list(csv.DictReader(f))

delivered_by_id = defaultdict(list)
refund_by_id = defaultdict(list)

for row in orders:
    if row["status"] == "DELIVERED":
        delivered_by_id[row["order_id"]].append(row)

    elif row["status"] == "REFUNDED":
        original_id = row["order_id"].removesuffix("-R")
        refund_by_id[original_id].append(row)

matched = 0
unmatched = 0
customer_mismatches = 0
examples = []

for original_id, refund_rows in refund_by_id.items():

    original_rows = delivered_by_id.get(original_id, [])

    if original_rows:
        matched += 1

        if not any(
            refund["customer_id"] == original["customer_id"]
            for refund in refund_rows
            for original in original_rows
        ):
            customer_mismatches += 1

        if len(examples) < 5:
            examples.append((original_id, original_rows[0], refund_rows[0]))

    else:
        unmatched += 1

print("=" * 60)
print("       REFUND LINK VALIDATION")
print("=" * 60)

print("\nUnique original order IDs with refunds:", len(refund_by_id))
print("Matched delivered orders:", matched)
print("Unmatched refund orders:", unmatched)
print("Customer mismatches:", customer_mismatches)

print("\nSAMPLE REFUND LINKS")

for original_id, original, refund in examples:
    print("\nOriginal:", original_id)
    print("Delivered GMV:", original["gmv"])
    print("Refund ID:", refund["order_id"])
    print("Refund GMV:", refund["gmv"])
    print("Customer matches:",
          original["customer_id"] == refund["customer_id"])

print("\nVALIDATION COMPLETED")
