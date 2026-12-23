
# ============================================================
# ZIPPTО NIGHT OWL
# EXPLORATORY DATA ANALYSIS (EDA)
# ============================================================

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path

# ------------------------------------------------------------
# 1. PROJECT PATHS
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs" / "eda"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

ORDERS_FILE = DATA_DIR / "orders_cleaned.csv"
REFUNDS_FILE = DATA_DIR / "refunds_cleaned.csv"

# ------------------------------------------------------------
# 2. LOAD DATA
# ------------------------------------------------------------

print("=" * 65)
print("             ZIPPTО NIGHT OWL - EDA ANALYSIS")
print("=" * 65)

orders = pd.read_csv(ORDERS_FILE)
refunds = pd.read_csv(REFUNDS_FILE)

print("\nDATASETS LOADED SUCCESSFULLY")

print("Orders:", len(orders))
print("Refund records:", len(refunds))

# ------------------------------------------------------------
# 3. DATA PREPARATION
# ------------------------------------------------------------

orders["created_at"] = pd.to_datetime(
    orders["created_at"], errors="coerce", utc=True
)

refunds["created_at"] = pd.to_datetime(
    refunds["created_at"], errors="coerce", utc=True
)

orders["gmv"] = pd.to_numeric(orders["gmv"], errors="coerce")
orders["discount"] = pd.to_numeric(orders["discount"], errors="coerce")
orders["delivery_fee"] = pd.to_numeric(
    orders["delivery_fee"], errors="coerce"
)

refunds["gmv"] = pd.to_numeric(refunds["gmv"], errors="coerce")

orders["status"] = orders["status"].astype(str).str.upper().str.strip()
refunds["status"] = refunds["status"].astype(str).str.upper().str.strip()

# Exclude test orders from business analysis
orders = orders[
    orders["is_test"].astype(str).str.lower().isin(["false", "0"])
].copy()

refunds = refunds[
    refunds["is_test"].astype(str).str.lower().isin(["false", "0"])
].copy()

# Delivered orders
delivered = orders[
    orders["status"] == "DELIVERED"
].copy()

print("\nDATA PREPARATION COMPLETED")
print("Valid business orders:", len(orders))
print("Delivered orders:", len(delivered))
print("Valid refund records:", len(refunds))

# Convert timestamps back to Indian Standard Time
orders["created_at"] = orders["created_at"].dt.tz_convert("Asia/Kolkata")
refunds["created_at"] = refunds["created_at"].dt.tz_convert("Asia/Kolkata")

# Extract local date and month
orders["date"] = orders["created_at"].dt.date
orders["month"] = orders["created_at"].dt.strftime("%Y-%m")

delivered["created_at"] = delivered["created_at"].dt.tz_convert("Asia/Kolkata")
delivered["date"] = delivered["created_at"].dt.date
delivered["month"] = delivered["created_at"].dt.strftime("%Y-%m")

refunds["date"] = refunds["created_at"].dt.date
refunds["month"] = refunds["created_at"].dt.strftime("%Y-%m")

sns.set_theme(style="whitegrid")

# ------------------------------------------------------------
# 4. ORDER STATUS DISTRIBUTION
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("1. ORDER STATUS DISTRIBUTION")
print("=" * 65)

status_counts = orders["status"].value_counts()

print(status_counts)

status_counts.to_csv(OUTPUT_DIR / "order_status_summary.csv")

plt.figure(figsize=(9, 6))

sns.countplot(
    data=orders,
    x="status",
    hue="status",
    order=status_counts.index,
    palette="Set2",
    legend=False
)

plt.title("Order Status Distribution")
plt.xlabel("Order Status")
plt.ylabel("Number of Orders")
plt.xticks(rotation=20)
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "01_order_status.png", dpi=300)
plt.close()

# ------------------------------------------------------------
# 5. REVENUE AND GMV ANALYSIS
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("2. REVENUE AND GMV ANALYSIS")
print("=" * 65)

total_gmv = delivered["gmv"].sum()
average_order_value = delivered["gmv"].mean()
total_discount = delivered["discount"].sum()
total_delivery_fee = delivered["delivery_fee"].sum()

print(f"Delivered GMV: Rs. {total_gmv:,.2f}")
print(f"Average Order GMV: Rs. {average_order_value:,.2f}")
print(f"Total Discounts: Rs. {total_discount:,.2f}")
print(f"Total Delivery Fees: Rs. {total_delivery_fee:,.2f}")

monthly_gmv = (
    delivered.groupby("month")["gmv"]
    .sum()
    .reset_index()
)

monthly_gmv.to_csv(
    OUTPUT_DIR / "monthly_gmv_summary.csv",
    index=False
)

plt.figure(figsize=(12, 6))

sns.lineplot(
    data=monthly_gmv,
    x="month",
    y="gmv",
    marker="o"
)

plt.title("Monthly Delivered GMV Trend")
plt.xlabel("Month")
plt.ylabel("GMV (Rs.)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "02_monthly_gmv.png", dpi=300)
plt.close()

# ------------------------------------------------------------
# 6. CITY-WISE PERFORMANCE
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("3. CITY-WISE PERFORMANCE")
print("=" * 65)

city_performance = (
    orders.groupby("city")
    .agg(
        total_orders=("order_id", "count"),
        unique_customers=("customer_id", "nunique")
    )
    .reset_index()
)

city_delivered = (
    delivered.groupby("city")
    .agg(
        delivered_orders=("order_id", "count"),
        delivered_gmv=("gmv", "sum"),
        average_order_gmv=("gmv", "mean")
    )
    .reset_index()
)

city_performance = city_performance.merge(
    city_delivered,
    on="city",
    how="left"
)

city_performance = city_performance.fillna(0)

city_performance = city_performance.sort_values(
    "delivered_gmv", ascending=False
)

print(city_performance.to_string(index=False))

city_performance.to_csv(
    OUTPUT_DIR / "city_performance.csv",
    index=False
)

plt.figure(figsize=(11, 6))

sns.barplot(
    data=city_performance,
    x="city",
    y="delivered_gmv",
    hue="city",
    palette="viridis",
    legend=False
)

plt.title("City-wise Delivered GMV")
plt.xlabel("City")
plt.ylabel("Delivered GMV (Rs.)")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "03_city_performance.png", dpi=300)
plt.close()

# ------------------------------------------------------------
# 7. MONTHLY AND DAILY ORDER TRENDS
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("4. MONTHLY AND DAILY ORDER TRENDS")
print("=" * 65)

monthly_orders = (
    orders.groupby("month")
    .size()
    .reset_index(name="order_count")
)

daily_orders = (
    orders.groupby("date")
    .size()
    .reset_index(name="order_count")
)

print("\nMonthly Orders:")
print(monthly_orders.to_string(index=False))

monthly_orders.to_csv(
    OUTPUT_DIR / "monthly_orders.csv", index=False
)

daily_orders.to_csv(
    OUTPUT_DIR / "daily_orders.csv", index=False
)

plt.figure(figsize=(12, 6))

sns.barplot(
    data=monthly_orders,
    x="month",
    y="order_count",
    hue="month",
    palette="Blues",
    legend=False
)

plt.title("Monthly Order Volume")
plt.xlabel("Month")
plt.ylabel("Number of Orders")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "04_monthly_orders.png", dpi=300)
plt.close()

plt.figure(figsize=(13, 6))

sns.lineplot(
    data=daily_orders,
    x="date",
    y="order_count"
)

plt.title("Daily Order Volume Trend")
plt.xlabel("Date")
plt.ylabel("Number of Orders")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "05_daily_orders.png", dpi=300)
plt.close()

# ------------------------------------------------------------
# 8. REFUND PATTERN ANALYSIS
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("5. REFUND PATTERN ANALYSIS")
print("=" * 65)

refund_count = len(refunds)

delivered_count = len(delivered)

refund_rate = (
    refund_count / delivered_count * 100
    if delivered_count else 0
)

print("Total Refund Records:", refund_count)
print("Total Delivered Orders:", delivered_count)
print(f"Refund-to-Delivered-Order Ratio: {refund_rate:.2f}%")

refund_city = (
    refunds.groupby("city")
    .size()
    .reset_index(name="refund_count")
    .sort_values("refund_count", ascending=False)
)

print("\nCity-wise Refund Records:")
print(refund_city.to_string(index=False))

refund_city.to_csv(
    OUTPUT_DIR / "refund_city_summary.csv",
    index=False
)

refund_monthly = (
    refunds.groupby("month")
    .size()
    .reset_index(name="refund_count")
)

refund_monthly.to_csv(
    OUTPUT_DIR / "monthly_refund_summary.csv",
    index=False
)

plt.figure(figsize=(11, 6))

sns.barplot(
    data=refund_city,
    x="city",
    y="refund_count",
    hue="city",
    palette="Reds",
    legend=False
)

plt.title("City-wise Refund Distribution")
plt.xlabel("City")
plt.ylabel("Refund Records")
plt.xticks(rotation=30)
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "06_city_refunds.png", dpi=300)
plt.close()

plt.figure(figsize=(12, 6))

sns.lineplot(
    data=refund_monthly,
    x="month",
    y="refund_count",
    marker="o"
)

plt.title("Monthly Refund Trend")
plt.xlabel("Month")
plt.ylabel("Refund Records")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "07_monthly_refunds.png", dpi=300)
plt.close()

# ------------------------------------------------------------
# 9. CUSTOMER PURCHASING BEHAVIOR
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("6. CUSTOMER PURCHASING BEHAVIOR")
print("=" * 65)

customer_summary = (
    delivered.groupby("customer_id")
    .agg(
        total_orders=("order_id", "count"),
        total_gmv=("gmv", "sum"),
        average_order_gmv=("gmv", "mean")
    )
    .reset_index()
)

total_customers = customer_summary["customer_id"].nunique()

repeat_customers = (
    customer_summary["total_orders"] > 1
).sum()

repeat_customer_rate = (
    repeat_customers / total_customers * 100
    if total_customers else 0
)

print("Total Purchasing Customers:", total_customers)
print("Repeat Customers:", repeat_customers)
print(f"Repeat Customer Rate: {repeat_customer_rate:.2f}%")

print("\nTop 10 Customers by GMV:")

top_customers = customer_summary.sort_values(
    "total_gmv", ascending=False
).head(10)

print(top_customers.to_string(index=False))

customer_summary.to_csv(
    OUTPUT_DIR / "customer_summary.csv",
    index=False
)

top_customers.to_csv(
    OUTPUT_DIR / "top_10_customers.csv",
    index=False
)

plt.figure(figsize=(12, 6))

sns.barplot(
    data=top_customers,
    x="customer_id",
    y="total_gmv",
    hue="customer_id",
    palette="magma",
    legend=False
)

plt.title("Top 10 Customers by Delivered GMV")
plt.xlabel("Customer ID")
plt.ylabel("Total GMV (Rs.)")
plt.xticks(rotation=45)
plt.tight_layout()

plt.savefig(OUTPUT_DIR / "08_top_customers.png", dpi=300)
plt.close()

# ------------------------------------------------------------
# 10. SAVE EDA SUMMARY
# ------------------------------------------------------------

summary = f"""
ZIPPTО NIGHT OWL - EDA SUMMARY

TOTAL BUSINESS ORDERS: {len(orders)}
TOTAL DELIVERED ORDERS: {len(delivered)}
TOTAL REFUND RECORDS: {refund_count}

DELIVERED GMV: Rs. {total_gmv:,.2f}
AVERAGE ORDER GMV: Rs. {average_order_value:,.2f}
TOTAL DISCOUNTS: Rs. {total_discount:,.2f}
TOTAL DELIVERY FEES: Rs. {total_delivery_fee:,.2f}

REFUND-TO-DELIVERED-ORDER RATIO: {refund_rate:.2f}%

TOTAL PURCHASING CUSTOMERS: {total_customers}
REPEAT CUSTOMERS: {repeat_customers}
REPEAT CUSTOMER RATE: {repeat_customer_rate:.2f}%

EDA ANALYSIS COMPLETED
"""

with open(
    OUTPUT_DIR / "eda_summary.txt",
    "w",
    encoding="utf-8"
) as file:
    file.write(summary)

print("\n" + "=" * 65)
print("EDA ANALYSIS COMPLETED SUCCESSFULLY")
print("=" * 65)

print(summary)

print("Charts and reports saved in:")
print(OUTPUT_DIR)
