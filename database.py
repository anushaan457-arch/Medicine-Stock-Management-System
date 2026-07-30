import sqlite3

conn = sqlite3.connect("medicine_stock.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS medicines(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    medicine_name TEXT,
    quantity INTEGER,
    price REAL,
    expiry_date TEXT,
    supplier TEXT
)
""")

conn.commit()
conn.close()

print("Database created successfully!")