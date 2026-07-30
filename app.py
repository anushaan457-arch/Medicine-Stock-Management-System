from flask import Flask, render_template, request, redirect, session
import sqlite3
from datetime import date

app = Flask(__name__)
app.secret_key = "medicine123"

@app.route("/")
def home():
    return render_template("home.html")




@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin123":
            session["user"] = username
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Invalid Username or Password")

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    # Total Medicines
    cursor.execute("SELECT COUNT(*) FROM medicines")
    total = cursor.fetchone()[0]

    # Low Stock
    cursor.execute("SELECT COUNT(*) FROM medicines WHERE quantity <= 10")
    low = cursor.fetchone()[0]

    # Expired Medicines
    cursor.execute("""
        SELECT COUNT(*)
        FROM medicines
        WHERE expiry_date < date('now')
    """)
    expired = cursor.fetchone()[0]

    # Total Suppliers
    cursor.execute("SELECT COUNT(DISTINCT supplier) FROM medicines")
    supplier = cursor.fetchone()[0]

    conn.close()

    return render_template(
        "dashboard.html",
        total=total,
        low=low,
        expired=expired,
        supplier=supplier
    )
# ⬇️ INSERT THE add_medicine() FUNCTION HERE

@app.route("/add_medicine", methods=["GET", "POST"])
def add_medicine():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        medicine_name = request.form["medicine_name"]
        quantity = request.form["quantity"]
        price = request.form["price"]
        expiry_date = request.form["expiry_date"]
        supplier = request.form["supplier"]

        conn = sqlite3.connect("medicine_stock.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO medicines
        (medicine_name, quantity, price, expiry_date, supplier)
        VALUES (?, ?, ?, ?, ?)
        """, (medicine_name, quantity, price, expiry_date, supplier))

        conn.commit()
        conn.close()

        return redirect("/dashboard")

    return render_template("add_medicine.html")

@app.route("/view_medicines")
def view_medicines():

    if "user" not in session:
        return redirect("/login")

    search = request.args.get("search", "")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    if search:
        cursor.execute("""
            SELECT * FROM medicines
            WHERE medicine_name LIKE ?
        """, ('%' + search + '%',))
    else:
        cursor.execute("SELECT * FROM medicines")

    medicines = cursor.fetchall()

    conn.close()

    return render_template(
        "view_medicines.html",
        medicines=medicines,
        search=search
    )
@app.route("/delete_medicine/<int:id>")
def delete_medicine(id):

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM medicines WHERE id = ?", (id,))

    conn.commit()
    conn.close()

    return redirect("/view_medicines")

@app.route("/edit_medicine/<int:id>", methods=["GET", "POST"])
def edit_medicine(id):

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    if request.method == "POST":

        medicine_name = request.form["medicine_name"]
        quantity = request.form["quantity"]
        price = request.form["price"]
        expiry_date = request.form["expiry_date"]
        supplier = request.form["supplier"]

        cursor.execute("""
        UPDATE medicines
        SET medicine_name=?,
            quantity=?,
            price=?,
            expiry_date=?,
            supplier=?
        WHERE id=?
        """, (medicine_name, quantity, price, expiry_date, supplier, id))

        conn.commit()
        conn.close()

        return redirect("/view_medicines")

    cursor.execute("SELECT * FROM medicines WHERE id=?", (id,))
    medicine = cursor.fetchone()

    conn.close()

    return render_template("edit_medicine.html", medicine=medicine)

@app.route("/stock_in/<int:id>", methods=["GET", "POST"])
@app.route("/stock_in", methods=["GET", "POST"])
def stock_in():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    if request.method == "POST":

        medicine_id = request.form["medicine_id"]
        qty = int(request.form["quantity"])

        cursor.execute("""
            UPDATE medicines
            SET quantity = quantity + ?,
                stock_in = stock_in + ?
            WHERE id = ?
        """, (qty, qty, medicine_id))

        conn.commit()

        return redirect("/view_medicines")

    cursor.execute("SELECT id, medicine_name FROM medicines")
    medicines = cursor.fetchall()

    conn.close()

    return render_template("stock_in.html", medicines=medicines)
@app.route("/stock_out", methods=["GET", "POST"])
def stock_out():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    if request.method == "POST":

        medicine_id = request.form["medicine_id"]
        qty = int(request.form["quantity"])

        cursor.execute("""
            UPDATE medicines
            SET quantity = quantity - ?,
                stock_out = stock_out + ?
            WHERE id = ?
        """, (qty, qty, medicine_id))

        conn.commit()

        return redirect("/view_medicines")

    cursor.execute("SELECT id, medicine_name FROM medicines")
    medicines = cursor.fetchall()

    conn.close()

    return render_template("stock_out.html", medicines=medicines)

@app.route("/reports")
def reports():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) FROM medicines")
    total = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM medicines WHERE quantity <= 10")
    low = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(DISTINCT supplier) FROM medicines")
    supplier = cursor.fetchone()[0]

    cursor.execute("SELECT * FROM medicines")
    medicines = cursor.fetchall()

    conn.close()

    return render_template(
        "reports.html",
        total=total,
        low=low,
        supplier=supplier,
        medicines=medicines
    )
@app.route("/low_stock")
def low_stock():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM medicines WHERE quantity <= 10")
    medicines = cursor.fetchall()

    conn.close()

    return render_template("view_medicines.html", medicines=medicines)


@app.route("/expired_medicines")
def expired_medicines():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM medicines
    WHERE expiry_date < date('now')
    """)
    medicines = cursor.fetchall()

    conn.close()

    return render_template("view_medicines.html", medicines=medicines)

 
@app.route("/suppliers")
def suppliers():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    cursor.execute("SELECT DISTINCT supplier FROM medicines")
    suppliers = cursor.fetchall()

    conn.close()

    return render_template("view_medicines.html", suppliers=suppliers)  
@app.route("/workers")
def workers():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM workers")
    workers = cursor.fetchall()

    conn.close()

    return render_template("workers.html", workers=workers)
@app.route("/add_worker", methods=["GET", "POST"])
def add_worker():

    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":

        full_name = request.form["full_name"]
        position = request.form["position"]
        phone = request.form["phone"]
        email = request.form["email"]
        salary = request.form["salary"]

        conn = sqlite3.connect("medicine_stock.db")
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO workers
        (full_name, position, phone, email, salary)
        VALUES (?, ?, ?, ?, ?)
        """, (full_name, position, phone, email, salary))

        conn.commit()
        conn.close()

        return redirect("/workers")

    return render_template("add_worker.html")  
@app.route("/edit_worker/<int:id>", methods=["GET", "POST"])
def edit_worker(id):

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    if request.method == "POST":

        full_name = request.form["full_name"]
        position = request.form["position"]
        phone = request.form["phone"]
        email = request.form["email"]
        salary = request.form["salary"]

        cursor.execute("""
        UPDATE workers
        SET full_name=?,
            position=?,
            phone=?,
            email=?,
            salary=?
        WHERE id=?
        """, (full_name, position, phone, email, salary, id))

        conn.commit()
        conn.close()

        return redirect("/workers")

    cursor.execute("SELECT * FROM workers WHERE id=?", (id,))
    worker = cursor.fetchone()

    conn.close()

    return render_template("edit_worker.html", worker=worker)   
@app.route("/delete_worker/<int:id>")
def delete_worker(id):

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM workers WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/workers")      



@app.route("/attendance")
def attendance():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM workers")
    workers = cursor.fetchall()

    conn.close()

    return render_template("attendance.html", workers=workers)

@app.route("/save_attendance", methods=["POST"])
def save_attendance():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM workers")
    workers = cursor.fetchall()

    today = date.today().strftime("%Y-%m-%d")

    for worker in workers:

        worker_id = worker[0]
        status = request.form.get(f"status_{worker_id}")

        cursor.execute("""
        INSERT INTO attendance (worker_id, attendance_date, status)
        VALUES (?, ?, ?)
        """, (worker_id, today, status))

    conn.commit()
    conn.close()

    return redirect("/attendance")  

@app.route("/attendance_report")
def attendance_report():

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT attendance.attendance_date,
           workers.full_name,
           workers.position,
           attendance.status,
           attendance.id
    FROM attendance
    JOIN workers
    ON attendance.worker_id = workers.id
    ORDER BY attendance.attendance_date DESC
    """)

    records = cursor.fetchall()

    conn.close()

    return render_template("attendance_report.html", records=records)

@app.route("/edit_attendance/<int:id>", methods=["GET", "POST"])
def edit_attendance(id):

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    if request.method == "POST":

        status = request.form["status"]

        cursor.execute(
            "UPDATE attendance SET status=? WHERE id=?",
            (status, id)
        )

        conn.commit()
        conn.close()

        return redirect("/attendance_report")

    cursor.execute("""
    SELECT attendance.id,
           workers.full_name,
           workers.position,
           attendance.attendance_date,
           attendance.status
    FROM attendance
    JOIN workers
    ON attendance.worker_id = workers.id
    WHERE attendance.id=?
    """, (id,))

    attendance = cursor.fetchone()

    conn.close()

    return render_template("edit_attendance.html", attendance=attendance)    

@app.route("/delete_attendance/<int:id>")
def delete_attendance(id):

    if "user" not in session:
        return redirect("/login")

    conn = sqlite3.connect("medicine_stock.db")
    cursor = conn.cursor()

    cursor.execute("DELETE FROM attendance WHERE id=?", (id,))

    conn.commit()
    conn.close()

    return redirect("/attendance_report")
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

conn = sqlite3.connect("medicine_stock.db")
cursor = conn.cursor()

try:
    cursor.execute("ALTER TABLE medicines ADD COLUMN stock_in INTEGER DEFAULT 0")
except:
    pass

try:
    cursor.execute("ALTER TABLE medicines ADD COLUMN stock_out INTEGER DEFAULT 0")
except:
    pass

conn.commit()
conn.close()

if __name__ == "__main__":
    app.run(debug=True)