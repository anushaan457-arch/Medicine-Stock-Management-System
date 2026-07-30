import sqlite3

conn = sqlite3.connect("medicine_stock.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    worker_id INTEGER,
    attendance_date TEXT,
    status TEXT,
    FOREIGN KEY(worker_id) REFERENCES workers(id)
)
""")

conn.commit()
conn.close()

print("Attendance table created successfully!")