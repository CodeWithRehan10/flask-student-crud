from flask import Flask, request, render_template, redirect, url_for, flash
import sqlite3

app = Flask(__name__)
app.secret_key = 'your_secret_key'

def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()
    cursor.execute('DROP TABLE IF EXISTS students')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_number INTEGER NOT NULL,
            student_class TEXT NOT NULL,
            marks TEXT NOT NULL,
            grade TEXT NOT NULL
        )
    ''')
    conn.commit()

@app.route('/')
def home():
    with sqlite3.connect('database.db') as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM students')
        students = cursor.fetchall()
    return render_template('index.html', students=students)

@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form['name']
        roll_number = request.form['roll_number']
        student_class = request.form['class_name']  # note this!
        marks = request.form['marks']
        grade = calculate_grade(int(marks))

        with sqlite3.connect('database.db') as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO students (name, roll_number, student_class, marks, grade)
                VALUES (?, ?, ?, ?, ?)
            ''', (name, roll_number, student_class, marks, grade))
            conn.commit()
        flash('Student added successfully!', 'success')
        return redirect(url_for('home'))
    return render_template('add.html')

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    with sqlite3.connect('database.db') as conn:
        cursor = conn.cursor()
        if request.method == 'POST':
            name = request.form['name']
            roll_number = request.form['roll_number']
            student_class = request.form['class_name']
            marks = request.form['marks']
            grade = calculate_grade(int(marks))
            cursor.execute('''
                UPDATE students SET name=?, roll_number=?, student_class=?, marks=?, grade=?
                WHERE id=?
            ''', (name, roll_number, student_class, marks, grade, id))
            conn.commit()
            flash('Student updated successfully!', 'success')
            return redirect(url_for('home'))
        cursor.execute('SELECT * FROM students WHERE id=?', (id,))
        student = cursor.fetchone()
    return render_template('edit.html', student=student)

@app.route('/delete/<int:id>')
def delete_student(id):
    with sqlite3.connect('database.db') as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM students WHERE id=?', (id,))
        conn.commit()
    flash('Student deleted successfully!', 'success')
    return redirect(url_for('home'))

def calculate_grade(marks):
    marks = int(marks)
    if marks >= 80:
        return 'A'
    elif marks >= 60:
        return 'B'
    elif marks >= 40:
        return 'C'
    else:
        return 'F'

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
