
import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

orders = pd.read_csv(
    BASE_DIR / "data" / "processed" / "orders_cleaned.csv"
)

orders["created_at"] = pd.to_datetime(
    orders["created_at"], utc=True
).dt.tz_convert("Asia/Kolkata")

orders = orders[
    orders["is_test"].astype(str).str.lower().isin(["false", "0"])
].copy()

orders["month"] = orders["created_at"].dt.strftime("%Y-%m")

delivered = orders[orders["status"] == "DELIVERED"].copy()

# 1. Order count validation
print("=" * 55)
print("EDA VALIDATION")
print("=" * 55)

assert len(orders) == 335647
print("PASS: Total order count")

# 2. Status validation
status = orders["status"].value_counts().to_dict()

assert status["DELIVERED"] == 316981
assert status["REFUNDED"] == 10005
assert status["CANCELLED"] == 8661

print("PASS: Order status distribution")

# 3. City validation
city_orders = orders.groupby("city")["order_id"].count()

assert city_orders.sum() == len(orders)
print("PASS: City-wise order totals")

# 4. Delivered GMV validation
city_gmv = delivered.groupby("city")["gmv"].sum()

assert round(city_gmv.sum(), 2) == 179631206.20
print("PASS: City-wise delivered GMV")

# 5. Monthly validation
monthly = orders.groupby("month").size()

assert monthly.sum() == len(orders)

expected = {
    "2026-08": 78399,
    "2026-09": 83019,
    "2026-10": 102197,
    "2026-11": 72032
}

assert monthly.to_dict() == expected

print("PASS: Monthly order totals")

# 6. Customer validation
customer = delivered.groupby("customer_id").agg(
    total_orders=("order_id", "count"),
    total_gmv=("gmv", "sum")
)

assert len(customer) == 40334

repeat = (customer["total_orders"] > 1).sum()

assert repeat == 37611

print("PASS: Customer purchasing analysis")

print("\n" + "=" * 55)
print("ALL EDA VALIDATIONS PASSED")
print("=" * 55)
