import sqlite3

conn = sqlite3.connect("medicine_stock.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS workers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    position TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    salary REAL
)
""")

conn.commit()
conn.close()

print("✅ Workers table created successfully!")