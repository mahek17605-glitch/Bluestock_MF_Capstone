
import sqlite3

# Connect to database
con = sqlite3.connect("data/processed/bluestock_mf.db")

# Read SQL file
with open("sql/queries.sql", "r") as file:
    sql_script = file.read()

# Split and execute each query
cur = con.cursor()

for i, query in enumerate(sql_script.split(";"), 1):
    if query.strip():
        print(f"\n===== QUERY {i} =====")
        try:
            cur.execute(query)
            rows = cur.fetchall()

            for row in rows[:10]:
                print(row)

            print("Rows returned:", len(rows))

        except sqlite3.Error as e:
            print("Error:", e)

con.close()

print("\nALL QUERIES EXECUTED!")
-