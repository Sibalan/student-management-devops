from flask import Flask, render_template, request, redirect, url_for
from flask_mysqldb import MySQL

app = Flask(__name__)

# ---------------- MYSQL CONFIG ----------------
# Change DB name if needed
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root123'
app.config['MYSQL_DB'] = 'student_mgmt_devops'

mysql = MySQL(app)

# ---------------- HOME ----------------
@app.route('/')
def index():
    return render_template('index.html')

# ================= STUDENTS =================

@app.route('/students', methods=['GET', 'POST'])
def students():
    cur = mysql.connection.cursor()

    # CREATE
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        course = request.form['course']

        cur.execute(
            "INSERT INTO students (name, email, course) VALUES (%s, %s, %s)",
            (name, email, course)
        )
        mysql.connection.commit()

    # READ
    cur.execute("SELECT * FROM students")
    data = cur.fetchall()
    cur.close()

    return render_template('students.html', students=data)

# UPDATE
@app.route('/update_student/<int:id>', methods=['POST'])
def update_student(id):
    name = request.form['name']
    email = request.form['email']
    course = request.form['course']

    cur = mysql.connection.cursor()
    cur.execute(
        "UPDATE students SET name=%s, email=%s, course=%s WHERE id=%s",
        (name, email, course, id)
    )
    mysql.connection.commit()
    cur.close()

    return redirect(url_for('students'))

# DELETE
@app.route('/delete_student/<int:id>')
def delete_student(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM students WHERE id=%s", (id,))
    mysql.connection.commit()
    cur.close()

    return redirect(url_for('students'))

# ================= ATTENDANCE =================

@app.route('/attendance', methods=['GET', 'POST'])
def attendance():
    cur = mysql.connection.cursor()

    # CREATE
    if request.method == 'POST':
        student_id = request.form['student_id']
        date = request.form['date']
        status = request.form['status']

        cur.execute(
            "INSERT INTO attendance (student_id, date, status) VALUES (%s, %s, %s)",
            (student_id, date, status)
        )
        mysql.connection.commit()

    # READ
    cur.execute("SELECT * FROM attendance")
    data = cur.fetchall()
    cur.close()

    return render_template('attendance.html', attendance=data)

# UPDATE
@app.route('/update_attendance/<int:id>', methods=['POST'])
def update_attendance(id):
    status = request.form['status']

    cur = mysql.connection.cursor()
    cur.execute(
        "UPDATE attendance SET status=%s WHERE id=%s",
        (status, id)
    )
    mysql.connection.commit()
    cur.close()

    return redirect(url_for('attendance'))

# DELETE
@app.route('/delete_attendance/<int:id>')
def delete_attendance(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM attendance WHERE id=%s", (id,))
    mysql.connection.commit()
    cur.close()

    return redirect(url_for('attendance'))

# ================= MARKS =================

@app.route('/marks', methods=['GET', 'POST'])
def marks():
    cur = mysql.connection.cursor()

    # CREATE
    if request.method == 'POST':
        student_id = request.form['student_id']
        subject = request.form['subject']
        marks = request.form['marks']

        cur.execute(
            "INSERT INTO marks (student_id, subject, marks) VALUES (%s, %s, %s)",
            (student_id, subject, marks)
        )
        mysql.connection.commit()

    # READ
    cur.execute("SELECT * FROM marks")
    data = cur.fetchall()
    cur.close()

    return render_template('marks.html', marks=data)

# UPDATE
@app.route('/update_marks/<int:id>', methods=['POST'])
def update_marks(id):
    marks = request.form['marks']

    cur = mysql.connection.cursor()
    cur.execute(
        "UPDATE marks SET marks=%s WHERE id=%s",
        (marks, id)
    )
    mysql.connection.commit()
    cur.close()

    return redirect(url_for('marks'))

# DELETE
@app.route('/delete_marks/<int:id>')
def delete_marks(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM marks WHERE id=%s", (id,))
    mysql.connection.commit()
    cur.close()

    return redirect(url_for('marks'))

# ================= FEES =================

@app.route('/fees', methods=['GET', 'POST'])
def fees():
    cur = mysql.connection.cursor()

    # CREATE
    if request.method == 'POST':
        student_id = request.form['student_id']
        amount = request.form['amount']
        status = request.form['status']

        cur.execute(
            "INSERT INTO fees (student_id, amount, status) VALUES (%s, %s, %s)",
            (student_id, amount, status)
        )
        mysql.connection.commit()

    # READ
    cur.execute("SELECT * FROM fees")
    data = cur.fetchall()
    cur.close()

    return render_template('fees.html', fees=data)

# UPDATE
@app.route('/update_fees/<int:id>', methods=['POST'])
def update_fees(id):
    status = request.form['status']

    cur = mysql.connection.cursor()
    cur.execute(
        "UPDATE fees SET status=%s WHERE id=%s",
        (status, id)
    )
    mysql.connection.commit()
    cur.close()

    return redirect(url_for('fees'))

# DELETE
@app.route('/delete_fees/<int:id>')
def delete_fees(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM fees WHERE id=%s", (id,))
    mysql.connection.commit()
    cur.close()

    return redirect(url_for('fees'))

# ================= REPORTS =================

@app.route('/reports')
def reports():
    cur = mysql.connection.cursor()

    # Student list
    cur.execute("SELECT * FROM students")
    students = cur.fetchall()

    # Summary data
    cur.execute("SELECT COUNT(*) FROM students")
    total_students = cur.fetchone()[0]

    cur.execute("SELECT IFNULL(SUM(amount),0) FROM fees WHERE status='Paid'")
    total_fees = cur.fetchone()[0]

    cur.close()

    return render_template(
        'reports.html',
        students=students,
        total_students=total_students,
        total_fees=total_fees
    )

# ---------------- RUN APP ----------------
if __name__ == '__main__':
    app.run(debug=True)
