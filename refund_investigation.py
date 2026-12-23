
import csv
from collections import defaultdict, Counter

FILE_PATH = "data/raw/orders.csv"

with open(FILE_PATH, "r", encoding="utf-8-sig", newline="") as f:
    orders = list(csv.DictReader(f))

# Group rows by order ID
grouped = defaultdict(list)

for row in orders:
    grouped[row["order_id"]].append(row)

refunds = [
    row for row in orders
    if row["status"] == "REFUNDED"
]

delivered = [
    row for row in orders
    if row["status"] == "DELIVERED"
]

print("=" * 60)
print("       REFUND INVESTIGATION")
print("=" * 60)

# 1. Refund samples
print("\n1. FIRST 10 REFUND RECORDS")

for row in refunds[:10]:
    print({
        "order_id": row["order_id"],
        "customer_id": row["customer_id"],
        "gmv": row["gmv"],
        "discount": row["discount"],
        "delivery_fee": row["delivery_fee"],
        "status": row["status"]
    })

# 2. Refund amounts
print("\n2. REFUND AMOUNT ANALYSIS")

refund_amounts = [float(row["gmv"]) for row in refunds]

print("Total refund rows:", len(refunds))
print("Negative GMV rows:", sum(x < 0 for x in refund_amounts))
print("Positive GMV rows:", sum(x > 0 for x in refund_amounts))
print("Total refund GMV:", round(sum(refund_amounts), 2))

# 3. Check customer relationship
print("\n3. CUSTOMER LINKAGE")

delivered_customers = {
    row["customer_id"] for row in delivered
}

refund_customers = {
    row["customer_id"] for row in refunds
}

print("Unique refund customers:", len(refund_customers))
print("Customers with delivered orders:",
      len(refund_customers & delivered_customers))

# 4. Check order ID overlap
print("\n4. ORDER ID OVERLAP")

delivered_ids = {
    row["order_id"] for row in delivered
}

refund_ids = {
    row["order_id"] for row in refunds
}

print("Refund IDs:", len(refund_ids))
print("Delivered IDs:", len(delivered_ids))
print("IDs appearing in both:", len(refund_ids & delivered_ids))

# 5. Status distribution for refund customers
print("\n5. STATUS DISTRIBUTION FOR REFUND CUSTOMERS")

customer_statuses = defaultdict(Counter)

for row in orders:
    if row["customer_id"] in refund_customers:
        customer_statuses[row["customer_id"]][row["status"]] += 1

combined = Counter()

for statuses in customer_statuses.values():
    for status, count in statuses.items():
        combined[status] += count

print(dict(combined))

print("\nINVESTIGATION COMPLETED")
