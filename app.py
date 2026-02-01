from flask import Flask, render_template, request, redirect, url_for
from flask_mysqldb import MySQL

app = Flask(__name__)

# ---------------- MYSQL CONFIG ----------------
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root123'   # change if needed
app.config['MYSQL_DB'] = 'student_mgmt_final'

mysql = MySQL(app)

# ---------------- CONSTANT SUBJECTS ----------------
SUBJECTS = ["devops", "full stack", "deep learning"]

# ---------------- GRADE LOGIC ----------------
def calculate_grade(marks):
    marks = int(marks)
    if marks >= 90:
        return "Distinction"
    elif marks >= 75:
        return "First Class"
    elif marks >= 60:
        return "Second Class"
    elif marks >= 40:
        return "Pass"
    else:
        return "Fail"

# ---------------- ENSURE SUBJECT ROWS ----------------
def ensure_subject_rows(student_id):
    cur = mysql.connection.cursor()

    for subject in SUBJECTS:
        # Marks
        cur.execute(
            "SELECT id FROM marks WHERE student_id=%s AND subject=%s",
            (student_id, subject)
        )
        if not cur.fetchone():
            cur.execute(
                "INSERT INTO marks (student_id, subject, marks, grade) "
                "VALUES (%s,%s,0,'Fail')",
                (student_id, subject)
            )

        # Attendance
        cur.execute(
            "SELECT id FROM attendance WHERE student_id=%s AND subject=%s",
            (student_id, subject)
        )
        if not cur.fetchone():
            cur.execute(
                "INSERT INTO attendance (student_id, subject, status) "
                "VALUES (%s,%s,'Absent')",
                (student_id, subject)
            )

    mysql.connection.commit()
    cur.close()

# ---------------- NAVBAR STUDENT LIST ----------------
@app.context_processor
def inject_students():
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, name FROM students")
    students = cur.fetchall()
    cur.close()
    return dict(nav_students=students)

# ====================================================
# STUDENTS CRUD
# ====================================================
@app.route("/", methods=["GET", "POST"])
@app.route("/students", methods=["GET", "POST"])
def students():
    cur = mysql.connection.cursor()

    # CREATE
    if request.method == "POST":
        cur.execute(
            "INSERT INTO students (name, email, course) VALUES (%s,%s,%s)",
            (request.form["name"],
             request.form["email"],
             request.form["course"])
        )
        mysql.connection.commit()

    # READ
    cur.execute("SELECT * FROM students")
    students = cur.fetchall()
    cur.close()

    return render_template("students.html", students=students)

# UPDATE STUDENT
@app.route("/update_student/<int:student_id>", methods=["POST"])
def update_student(student_id):
    cur = mysql.connection.cursor()
    cur.execute(
        "UPDATE students SET name=%s, email=%s, course=%s WHERE id=%s",
        (request.form["name"],
         request.form["email"],
         request.form["course"],
         student_id)
    )
    mysql.connection.commit()
    cur.close()
    return redirect("/students")

# DELETE STUDENT
@app.route("/delete_student/<int:student_id>")
def delete_student(student_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM students WHERE id=%s", (student_id,))
    mysql.connection.commit()
    cur.close()
    return redirect("/students")

# ====================================================
# ATTENDANCE CRUD
# ====================================================
@app.route("/attendance/<int:student_id>", methods=["GET", "POST"])
def attendance(student_id):
    ensure_subject_rows(student_id)
    cur = mysql.connection.cursor()

    # UPDATE
    if request.method == "POST":
        cur.execute(
            "UPDATE attendance SET status=%s "
            "WHERE student_id=%s AND subject=%s",
            (request.form["status"],
             student_id,
             request.form["subject"])
        )
        mysql.connection.commit()

    # READ
    cur.execute(
        "SELECT subject, status FROM attendance "
        "WHERE student_id=%s ORDER BY subject",
        (student_id,)
    )
    attendance_data = cur.fetchall()
    cur.close()

    return render_template(
        "attendance.html",
        student_id=student_id,
        attendance=attendance_data
    )

# DELETE ATTENDANCE
@app.route("/delete_attendance/<int:student_id>/<subject>")
def delete_attendance(student_id, subject):
    cur = mysql.connection.cursor()
    cur.execute(
        "DELETE FROM attendance WHERE student_id=%s AND subject=%s",
        (student_id, subject)
    )
    mysql.connection.commit()
    cur.close()
    return redirect(url_for("attendance", student_id=student_id))

# ====================================================
# MARKS CRUD (ATTENDANCE CONTROLLED)
# ====================================================
@app.route("/marks/<int:student_id>", methods=["GET", "POST"])
def marks(student_id):
    ensure_subject_rows(student_id)
    cur = mysql.connection.cursor()
    alert_message = None

    # CREATE / UPDATE
    if request.method == "POST":
        subject = request.form["subject"]
        marks_val = request.form["marks"]

        # Check attendance
        cur.execute(
            "SELECT status FROM attendance "
            "WHERE student_id=%s AND subject=%s",
            (student_id, subject)
        )
        status = cur.fetchone()

        if status and status[0] == "Absent":
            alert_message = (
                f"Marks cannot be updated. Student is ABSENT for {subject.upper()}."
            )
        else:
            grade = calculate_grade(marks_val)
            cur.execute(
                "UPDATE marks SET marks=%s, grade=%s "
                "WHERE student_id=%s AND subject=%s",
                (marks_val, grade, student_id, subject)
            )
            mysql.connection.commit()

    # READ
    cur.execute(
        "SELECT subject, marks, grade FROM marks "
        "WHERE student_id=%s ORDER BY subject",
        (student_id,)
    )
    marks_data = cur.fetchall()
    cur.close()

    return render_template(
        "marks.html",
        student_id=student_id,
        marks=marks_data,
        alert_message=alert_message
    )

# DELETE MARKS
@app.route("/delete_marks/<int:student_id>/<subject>")
def delete_marks(student_id, subject):
    cur = mysql.connection.cursor()

    # Check attendance before delete
    cur.execute(
        "SELECT status FROM attendance "
        "WHERE student_id=%s AND subject=%s",
        (student_id, subject)
    )
    status = cur.fetchone()

    if status and status[0] == "Present":
        cur.execute(
            "DELETE FROM marks WHERE student_id=%s AND subject=%s",
            (student_id, subject)
        )
        mysql.connection.commit()

    cur.close()
    return redirect(url_for("marks", student_id=student_id))

# ====================================================
# REPORT
# ====================================================
@app.route("/report/<int:student_id>")
def report(student_id):
    cur = mysql.connection.cursor()

    # Student info
    cur.execute("SELECT * FROM students WHERE id=%s", (student_id,))
    student = cur.fetchone()

    # Marks
    cur.execute(
        "SELECT subject, marks, grade FROM marks "
        "WHERE student_id=%s ORDER BY subject",
        (student_id,)
    )
    marks = cur.fetchall()

    # Total & grade
    cur.execute(
        "SELECT SUM(marks), AVG(marks) FROM marks WHERE student_id=%s",
        (student_id,)
    )
    total, avg = cur.fetchone()
    total = total or 0
    overall_grade = calculate_grade(avg or 0)

    # Attendance percentage
    attendance_percent = {}
    for subject in SUBJECTS:
        cur.execute(
            """
            SELECT
              SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END),
              COUNT(*)
            FROM attendance
            WHERE student_id=%s AND subject=%s
            """,
            (student_id, subject)
        )
        present, total_days = cur.fetchone()
        attendance_percent[subject] = (
            int((present / total_days) * 100) if total_days else 0
        )

    cur.close()

    return render_template(
        "report.html",
        student=student,
        marks=marks,
        total=total,
        overall_grade=overall_grade,
        attendance_percent=attendance_percent
    )

# ====================================================
# RUN APP
# ====================================================
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=9000, debug=True)
