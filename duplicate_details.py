
import csv
from collections import defaultdict, Counter

FILE_PATH = "data/raw/orders.csv"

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

# Count differences in each column
difference_counts = Counter()

for order_id, rows in repeated.items():

    for column in rows[0].keys():

        values = {row[column] for row in rows}

        if len(values) > 1:
            difference_counts[column] += 1

print("=" * 60)
print("       DUPLICATE FIELD DIFFERENCE ANALYSIS")
print("=" * 60)

print("\n1. COLUMNS WITH DIFFERENT VALUES")

for column, count in difference_counts.most_common():
    print(column, ":", count, "order IDs")

# Compare records excluding source_system
print("\n2. DIFFERENCES EXCLUDING SOURCE SYSTEM")

same_except_source = 0
different_other_fields = 0

for order_id, rows in repeated.items():

    columns = [
        c for c in rows[0].keys()
        if c != "source_system"
    ]

    if all(
        len({row[c] for row in rows}) == 1
        for c in columns
    ):
        same_except_source += 1
    else:
        different_other_fields += 1

print("Same except source_system:", same_except_source)
print("Different in other columns:", different_other_fields)

# Display examples of genuinely different records
print("\n3. EXAMPLES WITH OTHER FIELD DIFFERENCES")

shown = 0

for order_id, rows in repeated.items():

    different_columns = [
        c for c in rows[0].keys()
        if len({row[c] for row in rows}) > 1
    ]

    different_columns = [
        c for c in different_columns
        if c != "source_system"
    ]

    if different_columns:
        print("\nOrder ID:", order_id)
        print("Different columns:", different_columns)

        for row in rows:
            print({
                c: row[c] for c in different_columns
            })

        shown += 1

    if shown == 5:
        break

print("\nANALYSIS COMPLETED")
