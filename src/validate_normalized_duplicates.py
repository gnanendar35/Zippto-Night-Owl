
import csv
from pathlib import Path
from collections import defaultdict, Counter
from datetime import datetime, timezone, timedelta

BASE = Path(__file__).resolve().parent.parent
FILE = BASE / "data/raw/orders.csv"

IST = timezone(timedelta(hours=5, minutes=30))

CITY_MAP = {
    "bangalore": "Bengaluru",
    "bengaluru": "Bengaluru",
    "blr": "Bengaluru",
    "bombay": "Mumbai",
    "mumbai": "Mumbai",
    "gurgaon": "Gurugram",
    "gurugram": "Gurugram",
    "hyd": "Hyderabad",
    "hyderabad": "Hyderabad"
}

def normalize_city(value):
    value = value.strip()
    return CITY_MAP.get(value.lower(), value.title())

def normalize_timestamp(value, source):
    dt = datetime.fromisoformat(
        value.strip().replace("Z", "+00:00")
    )

    if dt.tzinfo is None:
        if source.strip().lower() == "legacy_pos":
            dt = dt.replace(tzinfo=timezone.utc)
        else:
            dt = dt.replace(tzinfo=IST)

    return dt.astimezone(IST).isoformat()

with open(FILE, encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f))

groups = defaultdict(list)

for row in rows:
    groups[row["order_id"]].append(row)

duplicate_groups = {
    order_id: records
    for order_id, records in groups.items()
    if len(records) > 1
}

field_conflicts = Counter()
conflicting_groups = 0
equivalent_groups = 0
examples = []

for order_id, records in duplicate_groups.items():

    normalized = []

    for original in records:

        row = original.copy()

        row["city"] = normalize_city(row["city"])
        row["created_at"] = normalize_timestamp(
            row["created_at"],
            row["source_system"]
        )

        normalized.append(row)

    # Source system is provenance, not a business transaction field.
    business_fields = [
        field for field in normalized[0]
        if field != "source_system"
    ]

    differences = []

    for field in business_fields:

        values = {row[field] for row in normalized}

        if len(values) > 1:
            differences.append(field)
            field_conflicts[field] += 1

    if differences:
        conflicting_groups += 1

        if len(examples) < 10:
            examples.append((order_id, differences, normalized))
    else:
        equivalent_groups += 1

print("=" * 65)
print("     NORMALIZED DUPLICATE VALIDATION")
print("=" * 65)

print("\nTotal duplicate groups:", len(duplicate_groups))
print("Equivalent after normalization:", equivalent_groups)
print("Groups with business conflicts:", conflicting_groups)

print("\nBUSINESS FIELD CONFLICTS")

for field, count in field_conflicts.most_common():
    print(f"{field}: {count} groups")

print("\nSAMPLE CONFLICTS")

for order_id, differences, records in examples:
    print("\nOrder ID:", order_id)
    print("Conflicting fields:", differences)

    for field in differences:
        print(field, "=>", [r[field] for r in records])

print("\nVALIDATION COMPLETED")
