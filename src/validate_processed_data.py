
import csv
from pathlib import Path
from collections import Counter

BASE = Path(__file__).resolve().parent.parent
PROCESSED = BASE / "data" / "processed"

def load_csv(filename):
    path = PROCESSED / filename

    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

orders = load_csv("orders_cleaned.csv")
refunds = load_csv("refunds_cleaned.csv")
audit = load_csv("duplicate_audit.csv")

print("=" * 65)
print("       PROCESSED DATA VALIDATION")
print("=" * 65)

# 1. Row counts
print("\n1. ROW COUNT VALIDATION")

print("Cleaned orders:", len(orders))
print("Refund records:", len(refunds))
print("Audit records:", len(audit))

# 2. Unique order IDs
print("\n2. UNIQUE ORDER VALIDATION")

order_ids = [r["order_id"] for r in orders]

print("Unique IDs:", len(set(order_ids)))
print("Duplicate IDs:", len(order_ids) - len(set(order_ids)))

# 3. Status validation
print("\n3. ORDER STATUS VALIDATION")

status_counts = Counter(r["status"] for r in orders)

for status, count in sorted(status_counts.items()):
    print(f"{status}: {count}")

# 4. Refund file consistency
print("\n4. REFUND FILE VALIDATION")

expected_refunds = [
    r for r in orders if r["status"] == "REFUNDED"
]

print("Refunds in cleaned orders:", len(expected_refunds))
print("Rows in separate refund file:", len(refunds))

refund_ids = Counter(r["order_id"] for r in refunds)
clean_refund_ids = Counter(r["order_id"] for r in expected_refunds)

print("Refund IDs match:",
      refund_ids == clean_refund_ids)

# 5. Negative refund GMV
print("\n5. REFUND GMV VALIDATION")

negative_refunds = 0
non_negative_refunds = 0

for row in refunds:
    value = float(row["gmv"])

    if value < 0:
        negative_refunds += 1
    else:
        non_negative_refunds += 1

print("Negative refund GMV:", negative_refunds)
print("Non-negative refund GMV:", non_negative_refunds)

# 6. Duplicate audit validation
print("\n6. DUPLICATE AUDIT VALIDATION")

roles = Counter(r["record_role"] for r in audit)

print("Canonical audit records:", roles["CANONICAL"])
print("Repeated audit records:", roles["REPEATED"])
print("Total audit records:", len(audit))

# 7. Financial summary
print("\n7. GMV VALIDATION")

total_gmv = sum(float(r["gmv"]) for r in orders)
delivered_gmv = sum(
    float(r["gmv"])
    for r in orders
    if r["status"] == "DELIVERED"
)

refund_gmv = sum(
    float(r["gmv"])
    for r in refunds
)

cancelled_gmv = sum(
    float(r["gmv"])
    for r in orders
    if r["status"] == "CANCELLED"
)

print(f"Total GMV: {total_gmv:.2f}")
print(f"Delivered GMV: {delivered_gmv:.2f}")
print(f"Refund GMV: {refund_gmv:.2f}")
print(f"Cancelled GMV: {cancelled_gmv:.2f}")

print("\n8. FINAL VALIDATION")

checks = {
    "Unique order IDs": len(order_ids) == len(set(order_ids)),
    "Refund file consistency": refund_ids == clean_refund_ids,
    "Audit row count": len(audit) == 340249,
    "Audit roles": (
        roles["CANONICAL"] == 336547
        and roles["REPEATED"] == 3702
    ),
    "Cleaned row count": len(orders) == 335647,
    "Refund count": len(refunds) == 10005
}

for name, passed in checks.items():
    print(f"{name}: {'PASS' if passed else 'FAIL'}")

print("\nOVERALL RESULT:",
      "PASS" if all(checks.values()) else "FAIL")

print("\nVALIDATION COMPLETED")
