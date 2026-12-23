
import sqlite3

DB_PATH = "outputs/zippto_night_owl.db"
SQL_PATH = "sql/02_business_analysis.sql"

conn = sqlite3.connect(DB_PATH)

with open(SQL_PATH, "r", encoding="utf-8") as file:
    sql_script = file.read()

# Execute all 12 SQL queries and display results
cursor = conn.cursor()
statements = sqlite3.complete_statement

buffer = ""
query_number = 0

for line in sql_script.splitlines():
    if line.strip().startswith("--"):
        continue

    buffer += line + "\n"

    if statements(buffer):
        query = buffer.strip()
        buffer = ""

        if not query:
            continue

        query_number += 1
        print("\n" + "=" * 60)
        print(f"QUERY {query_number}")
        print("=" * 60)

        try:
            cursor.execute(query)

            if cursor.description:
                columns = [col[0] for col in cursor.description]
                print(" | ".join(columns))

                for row in cursor.fetchall():
                    print(row)
            else:
                print("Executed successfully")

        except sqlite3.Error as error:
            print("SQL ERROR:", error)
            conn.close()
            raise

conn.close()

print("\n" + "=" * 60)
print("BUSINESS ANALYSIS COMPLETED")
print("=" * 60)
