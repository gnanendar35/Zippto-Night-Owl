
import csv
from pathlib import Path
from datetime import datetime, timezone, timedelta
from collections import defaultdict, Counter

# ============================================================
# ZIPPTO NIGHT OWL - FINAL DATA CLEANING PIPELINE
# ============================================================

BASE_DIR = Path(__file__).resolve().parent.parent

RAW_FILE = BASE_DIR / "data" / "raw" / "orders.csv"
OUTPUT_DIR = BASE_DIR / "data" / "processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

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


# ============================================================
# 1. HELPER FUNCTIONS
# ============================================================

def normalize_city(value):

    value = value.strip()

    if not value:
        return ""

    return CITY_MAP.get(value.lower(), value.title())


def normalize_timestamp(value, source_system):

    if not value or not value.strip():
        return ""

    dt = datetime.fromisoformat(
        value.strip().replace("Z", "+00:00")
    )

    if dt.tzinfo is None:

        if source_system.strip().lower() == "legacy_pos":
            dt = dt.replace(tzinfo=timezone.utc)
        else:
            dt = dt.replace(tzinfo=IST)

    return dt.astimezone(IST).isoformat()


def is_test_order(value):

    return str(value).strip().lower() in {
        "true", "1", "yes"
    }


def normalize_row(original):

    row = {
        key: value.strip() if value is not None else ""
        for key, value in original.items()
    }

    row["order_id"] = row["order_id"].strip()
    row["customer_id"] = row["customer_id"].strip()
    row["status"] = row["status"].upper()

    row["city"] = normalize_city(row["city"])

    row["created_at"] = normalize_timestamp(
        row["created_at"],
        row["source_system"]
    )

    if not row["order_id"]:
        raise ValueError("Missing order ID.")

    if row["status"] not in {
        "DELIVERED", "REFUNDED", "CANCELLED"
    }:
        raise ValueError(
            f"Unexpected status: {row['status']}"
        )

    if row["gmv"]:
        try:
            float(row["gmv"])
        except ValueError:
            raise ValueError(
                f"Invalid GMV for {row['order_id']}: {row['gmv']}"
            )

    return row


# ============================================================
# 2. LOAD RAW DATA
# ============================================================

print("=" * 65)
print("       ZIPPTO NIGHT OWL - FINAL CLEANING PIPELINE")
print("=" * 65)

if not RAW_FILE.exists():
    raise FileNotFoundError(RAW_FILE)

with open(
    RAW_FILE,
    "r",
    encoding="utf-8-sig",
    newline=""
) as file:

    reader = csv.DictReader(file)

    if not reader.fieldnames:
        raise ValueError("CSV headers are missing.")

    original_fields = reader.fieldnames
    raw_orders = list(reader)

print("\nRAW DATA LOADED")
print("Total raw rows:", len(raw_orders))


# ============================================================
# 3. NORMALIZE ALL RECORDS
# ============================================================

print("\nNORMALIZING RECORDS...")

normalized_orders = []

for row_number, original in enumerate(raw_orders, start=2):

    try:
        normalized_orders.append(normalize_row(original))

    except Exception as error:
        raise ValueError(
            f"Error at CSV row {row_number}: {error}"
        ) from error

print("City normalization completed.")
print("Timestamp normalization to IST completed.")
print("Status normalization completed.")


# ============================================================
# 4. GROUP RECORDS BY ORDER ID
# ============================================================

groups = defaultdict(list)

for row in normalized_orders:
    groups[row["order_id"]].append(row)

duplicate_groups = {
    order_id: records
    for order_id, records in groups.items()
    if len(records) > 1
}

print("\nDUPLICATE INVESTIGATION")
print("Unique order IDs:", len(groups))
print("Duplicate groups:", len(duplicate_groups))
print(
    "Extra duplicate rows:",
    sum(len(records) - 1 for records in duplicate_groups.values())
)


# ============================================================
# 5. VERIFY NORMALIZED DUPLICATES
# ============================================================

print("\nVERIFYING DUPLICATE EQUIVALENCE...")

# Source system is provenance, not a business transaction field.
# Its values will be preserved separately.

business_fields = [
    field for field in original_fields
    if field not in {"source_system", "city", "created_at"}
]

business_fields += ["city", "created_at"]

canonical_orders = []
duplicate_audit = []

for order_id, records in groups.items():

    reference = records[0]

    for record in records[1:]:

        differences = [
            field
            for field in business_fields
            if record[field] != reference[field]
        ]

        if differences:

            raise ValueError(
                f"Conflicting duplicate order: {order_id}. "
                f"Fields: {differences}. "
                "Cleaning stopped to prevent data loss."
            )

    # Preserve every original normalized duplicate record.
    for index, record in enumerate(records):

        audit_record = record.copy()

        audit_record["duplicate_group_size"] = len(records)

        audit_record["record_role"] = (
            "CANONICAL" if index == 0 else "REPEATED"
        )

        duplicate_audit.append(audit_record)

    canonical = reference.copy()

    # Preserve all source systems associated with this order.
    canonical["source_systems"] = "|".join(
        sorted(set(
            record["source_system"]
            for record in records
            if record["source_system"]
        ))
    )

    canonical["duplicate_count"] = len(records) - 1

    canonical_orders.append(canonical)

print("All duplicate groups passed business-field validation.")
print("Canonical records:", len(canonical_orders))
print("Audit records:", len(duplicate_audit))


# ============================================================
# 6. EXCLUDE TEST ORDERS
# ============================================================

print("\nEXCLUDING TEST ORDERS...")

raw_test_rows = sum(
    1 for row in raw_orders
    if is_test_order(row["is_test"])
)

test_orders = [
    row for row in canonical_orders
    if is_test_order(row["is_test"])
]

clean_orders = [
    row for row in canonical_orders
    if not is_test_order(row["is_test"])
]

print("Raw test rows:", raw_test_rows)
print("Unique test orders excluded:", len(test_orders))
print("Remaining canonical orders:", len(clean_orders))


# ============================================================
# 7. REFUND LINK VALIDATION
# ============================================================

print("\nVALIDATING REFUND LINKS...")

delivered_by_id = defaultdict(list)
refund_by_id = defaultdict(list)

for row in clean_orders:

    if row["status"] == "DELIVERED":
        delivered_by_id[row["order_id"]].append(row)

    elif row["status"] == "REFUNDED":

        original_id = row["order_id"].removesuffix("-R")

        refund_by_id[original_id].append(row)

matched = 0
unmatched = 0
customer_mismatches = 0

for original_id, refunds in refund_by_id.items():

    originals = delivered_by_id.get(original_id, [])

    if originals:

        matched += 1

        if not all(
            refund["customer_id"] == original["customer_id"]
            for refund in refunds
            for original in originals
        ):
            customer_mismatches += 1

    else:
        unmatched += 1

print("Unique refunded original IDs:", len(refund_by_id))
print("Matched delivered orders:", matched)
print("Unmatched refund orders:", unmatched)
print("Customer mismatches:", customer_mismatches)

if unmatched or customer_mismatches:

    raise ValueError(
        "Refund validation failed. "
        "Check original and refund transactions."
    )


# ============================================================
# 8. PREPARE OUTPUT DATASETS
# ============================================================

print("\nPREPARING OUTPUT DATASETS...")

extra_fields = [
    "original_order_id",
    "source_systems",
    "duplicate_count"
]

output_fields = original_fields + extra_fields

for row in clean_orders:

    if row["status"] == "REFUNDED":
        row["original_order_id"] = (
            row["order_id"].removesuffix("-R")
        )
    else:
        row["original_order_id"] = ""

refund_orders = [
    row for row in clean_orders
    if row["status"] == "REFUNDED"
]


# ============================================================
# 9. SAVE CSV FILES
# ============================================================

def save_csv(path, rows, fields):

    with open(
        path,
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
            extrasaction="ignore"
        )

        writer.writeheader()
        writer.writerows(rows)


save_csv(
    OUTPUT_DIR / "orders_cleaned.csv",
    clean_orders,
    output_fields
)

save_csv(
    OUTPUT_DIR / "refunds_cleaned.csv",
    refund_orders,
    output_fields
)

audit_fields = (
    original_fields
    + ["duplicate_group_size", "record_role"]
)

save_csv(
    OUTPUT_DIR / "duplicate_audit.csv",
    duplicate_audit,
    audit_fields
)


# ============================================================
# 10. GENERATE CLEANING SUMMARY
# ============================================================

status_counts = Counter(
    row["status"] for row in clean_orders
)

summary = [
    "ZIPPTO NIGHT OWL - FINAL CLEANING SUMMARY",
    "=" * 55,
    f"Raw rows: {len(raw_orders)}",
    f"Unique order IDs: {len(canonical_orders)}",
    f"Duplicate groups: {len(duplicate_groups)}",
    f"Extra duplicate rows: {len(raw_orders) - len(canonical_orders)}",
    f"Raw test rows: {raw_test_rows}",
    f"Unique test orders excluded: {len(test_orders)}",
    f"Final cleaned rows: {len(clean_orders)}",
    "",
    "STATUS COUNTS",
    f"Delivered: {status_counts['DELIVERED']}",
    f"Refunded: {status_counts['REFUNDED']}",
    f"Cancelled: {status_counts['CANCELLED']}",
    "",
    "REFUND VALIDATION",
    f"Matched: {matched}",
    f"Unmatched: {unmatched}",
    f"Customer mismatches: {customer_mismatches}",
    "",
    "OUTPUT FILES",
    "orders_cleaned.csv",
    "refunds_cleaned.csv",
    "duplicate_audit.csv",
    "cleaning_summary.txt",
    "",
    "FINAL CLEANING COMPLETED"
]

with open(
    OUTPUT_DIR / "cleaning_summary.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("\n".join(summary))


# ============================================================
# 11. FINAL VALIDATION
# ============================================================

print("\n" + "=" * 65)
print("       FINAL CLEANING VALIDATION")
print("=" * 65)

print("\nRaw rows:", len(raw_orders))
print("Canonical orders:", len(canonical_orders))
print("Duplicate groups:", len(duplicate_groups))
print("Duplicate extra rows:", len(raw_orders) - len(canonical_orders))
print("Test rows in raw data:", raw_test_rows)
print("Unique test orders excluded:", len(test_orders))
print("Final cleaned rows:", len(clean_orders))

print("\nFINAL STATUS COUNTS")

for status, count in sorted(status_counts.items()):
    print(f"{status}: {count}")

print("\nREFUND VALIDATION")
print("Matched:", matched)
print("Unmatched:", unmatched)
print("Customer mismatches:", customer_mismatches)

print("\nOUTPUT DIRECTORY:")
print(OUTPUT_DIR)

print("\nOUTPUT FILES CREATED:")
print("1. orders_cleaned.csv")
print("2. refunds_cleaned.csv")
print("3. duplicate_audit.csv")
print("4. cleaning_summary.txt")

print("\nDATA CLEANING PIPELINE COMPLETED SUCCESSFULLY")
