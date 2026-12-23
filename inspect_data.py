
import os
import csv
import json

# Project dataset folder
DATA_FOLDER = os.path.join("data", "raw")

print("=" * 60)
print("       ZIPTO NIGHT OWL - DATA INSPECTION")
print("=" * 60)

# Check folder
if not os.path.exists(DATA_FOLDER):
    print("ERROR: Raw data folder not found!")
    exit()

files = os.listdir(DATA_FOLDER)

print(f"\nTotal files found: {len(files)}")

# Inspect each file
for file in sorted(files):

    file_path = os.path.join(DATA_FOLDER, file)

    print("\n" + "=" * 60)
    print("FILE:", file)
    print("=" * 60)

    # CSV inspection
    if file.endswith(".csv"):

        with open(file_path, "r", encoding="utf-8-sig", newline="") as f:

            reader = csv.reader(f)
            rows = list(reader)

            if not rows:
                print("Empty CSV file")
                continue

            headers = rows[0]
            data = rows[1:]

            print("Columns:", headers)
            print("Total rows:", len(data))
            print("Total columns:", len(headers))

            print("\nFirst 3 records:")

            for row in data[:3]:
                print(dict(zip(headers, row)))

            # Missing values
            missing = {}

            for index, column in enumerate(headers):
                count = sum(
                    1 for row in data
                    if index >= len(row) or row[index].strip() == ""
                )

                if count > 0:
                    missing[column] = count

            print("\nMissing values:", missing)

            # Duplicate records
            duplicates = len(data) - len(
                {tuple(row) for row in data}
            )

            print("Duplicate rows:", duplicates)

    # JSON inspection
    elif file.endswith(".json"):

        with open(file_path, "r", encoding="utf-8") as f:
            content = json.load(f)

        print("JSON content:")
        print(json.dumps(content, indent=4))

    # Markdown inspection
    elif file.endswith(".md"):

        with open(file_path, "r", encoding="utf-8") as f:
            content = f.read()

        print(content)

print("\n" + "=" * 60)
print("       DATA INSPECTION COMPLETED")
print("=" * 60)
