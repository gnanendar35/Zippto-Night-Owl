
import csv
from collections import defaultdict, Counter
from datetime import datetime, timezone, timedelta

FILE_PATH = "data/raw/orders.csv"

IST = timezone(timedelta(hours=5, minutes=30))

CITY_MAP = {
    "bengaluru": "Bengaluru",
    "bangalore": "Bengaluru",
    "blr": "Bengaluru",
    "mumbai": "Mumbai",
    "bombay": "Mumbai",
    "gurugram": "Gurugram",
    "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad",
    "hyd": "Hyderabad"
}

def normalize_city(city):
    return CITY_MAP.get(city.strip().lower(), city.strip().title())


def normalize_timestamp(timestamp, source):
    if source == "legacy_pos":
        dt = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        dt = dt.astimezone(IST)

    elif source == "app":
        dt = datetime.fromisoformat(timestamp)
        dt = dt.replace(tzinfo=IST)

    else:
        raise ValueError(f"Unknown source system: {source}")

    return dt.isoformat()


with open(FILE_PATH, "r", encoding="utf-8-sig", newline="") as f:
    orders = list(csv.DictReader(f))

grouped = defaultdict(list)

for row in orders:
    grouped[row["order_id"]].append(row)

repeated = {
    order_id: rows
    for order_id, rows in grouped.items()
    if len(rows) > 1
}

print("=" * 65)
print("       CANONICAL DUPLICATE VALIDATION")
print("=" * 65)

normalized_duplicate_groups = 0
conflict_groups = 0
normalization_errors = 0
conflict_examples = []

# Exclude source_system because it identifies the recording system.
# Normalize city and timestamp before comparing records.
for order_id, rows in repeated.items():

    signatures = []

    for row in rows:
        try:
            normalized = row.copy()

            normalized["city"] = normalize_city(row["city"])

            normalized["created_at"] = normalize_timestamp(
                row["created_at"],
                row["source_system"]
            )

            normalized.pop("source_system")

            signature = tuple(sorted(normalized.items()))
            signatures.append(signature)

        except Exception as error:
            normalization_errors += 1
            signatures.append(None)

    if None in signatures:
        continue

    if len(set(signatures)) == 1:
        normalized_duplicate_groups += 1
    else:
        conflict_groups += 1

        if len(conflict_examples) < 10:
            conflict_examples.append((order_id, rows))

print("\n1. VALIDATION SUMMARY")
print("Repeated order ID groups:", len(repeated))
print("Identical after normalization:", normalized_duplicate_groups)
print("Remaining conflicting groups:", conflict_groups)
print("Normalization errors:", normalization_errors)

print("\n2. CONFLICT EXAMPLES")

for order_id, rows in conflict_examples:
    print("\nOrder ID:", order_id)

    for row in rows:
        print({
            "status": row["status"],
            "gmv": row["gmv"],
            "discount": row["discount"],
            "delivery_fee": row["delivery_fee"],
            "city": row["city"],
            "created_at": row["created_at"],
            "source_system": row["source_system"]
        })

print("\nVALIDATION COMPLETED")
