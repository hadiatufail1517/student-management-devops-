import os
import mysql.connector
from flask import Flask, render_template, request, redirect

app = Flask(__name__)


def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "student-db"),
        user=os.getenv("DB_USER", "studentuser"),
        password=os.environ["DB_PASSWORD"],
        database=os.getenv("DB_NAME", "studentdb")
    )


@app.route("/")
def home():
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INT AUTO_INCREMENT PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            registration VARCHAR(100) NOT NULL
        )
    """)

    db.commit()

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    cursor.close()
    db.close()

    return render_template("index.html", students=students)


@app.route("/add", methods=["POST"])
def add_student():
    name = request.form["name"]
    registration = request.form["registration"]

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "INSERT INTO students (name, registration) VALUES (%s, %s)",
        (name, registration)
    )

    db.commit()
    cursor.close()
    db.close()

    return redirect("/")


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "DELETE FROM students WHERE id = %s",
        (student_id,)
    )

    db.commit()
    cursor.close()
    db.close()

    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
