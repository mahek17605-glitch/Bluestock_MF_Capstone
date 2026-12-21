
import sqlite3

# Connect to SQLite database
con = sqlite3.connect("data/processed/bluestock_mf.db")
cur = con.cursor()

# Get all database tables
tables = cur.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
).fetchall()

print("===== DATABASE TABLES =====")

for table in tables:
    print(table[0])

print("\n===== TABLE COLUMNS =====")

for table in tables:
    table_name = table[0]

    columns = cur.execute(
        f"PRAGMA table_info({table_name})"
    ).fetchall()

    print("\nTable:", table_name)

    for column in columns:
        print(" -", column[1])

con.close()

print("\nDATABASE VERIFICATION COMPLETED!")

