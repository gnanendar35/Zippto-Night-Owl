
import csv
from collections import defaultdict, Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
FILE = BASE / "data/raw/orders.csv"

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

print("=" * 65)
print("       DUPLICATE ORDER INVESTIGATION")
print("=" * 65)

print("\nDuplicate groups:", len(duplicate_groups))

field_changes = Counter()
identical_groups = 0
conflicting_groups = 0

examples = []

for order_id, records in duplicate_groups.items():

    differences = []

    for field in records[0]:

        values = {
            record[field].strip()
            for record in records
        }

        if len(values) > 1:
            differences.append(field)
            field_changes[field] += 1

    if differences:
        conflicting_groups += 1

        if len(examples) < 10:
            examples.append((order_id, records, differences))

    else:
        identical_groups += 1

print("Exact duplicate groups:", identical_groups)
print("Groups with differences:", conflicting_groups)

print("\nFIELDS THAT DIFFER")

for field, count in field_changes.most_common():
    print(f"{field}: {count} groups")

print("\nSAMPLE CONFLICTING RECORDS")

for order_id, records, differences in examples:

    print("\nOrder ID:", order_id)
    print("Number of records:", len(records))
    print("Different fields:", differences)

    for field in differences:
        print(
            field,
            "=>",
            [record[field] for record in records]
        )

print("\nDUPLICATE INVESTIGATION COMPLETED")
