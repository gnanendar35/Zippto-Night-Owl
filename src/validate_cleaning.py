
import csv
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
RAW = BASE / "data/raw/orders.csv"
CLEAN = BASE / "data/processed/orders_cleaned.csv"

def load(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

raw = load(RAW)
clean = load(CLEAN)

def is_test(row):
    return row["is_test"].strip().lower() in {
        "true", "1", "yes"
    }

raw_test = [r for r in raw if is_test(r)]

test_ids = {r["order_id"] for r in raw_test}
clean_ids = {r["order_id"] for r in clean}

duplicate_counts = Counter(r["order_id"] for r in raw)
duplicate_ids = {
    order_id for order_id, count in duplicate_counts.items()
    if count > 1
}

print("=" * 60)
print("       CLEANING DISCREPANCY INVESTIGATION")
print("=" * 60)

print("\nTEST ORDER VALIDATION")
print("Raw test rows:", len(raw_test))
print("Unique test order IDs:", len(test_ids))
print("Test rows belonging to duplicate IDs:",
      sum(1 for r in raw_test if r["order_id"] in duplicate_ids))
print("Test IDs still present in cleaned data:",
      len(test_ids & clean_ids))

print("\nDUPLICATE VALIDATION")
print("Raw rows:", len(raw))
print("Unique order IDs:", len(duplicate_counts))
print("Duplicate IDs:", len(duplicate_ids))
print("Extra duplicate rows:",
      len(raw) - len(duplicate_counts))

print("\nCLEANED DATA VALIDATION")
print("Cleaned rows:", len(clean))
print("Cleaned duplicate IDs:",
      len(clean) - len(clean_ids))

print("\nTEST ORDER STATUS BREAKDOWN")
print(dict(Counter(r["status"] for r in raw_test)))

print("\nINVESTIGATION COMPLETED")
