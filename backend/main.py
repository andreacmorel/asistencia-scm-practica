
import sqlite3
from datetime import datetime
from pathlib import Path

from flask import Flask, request, jsonify

from backend.database import get_connection, init_database


BASE_DIR = Path(__file__).resolve().parent.parent

app = Flask(
    __name__,
    static_folder=str(BASE_DIR / "frontend"),
    static_url_path=""
)

init_database()


# Pagina principal
@app.route("/")
def index():
    return app.send_static_file("index.html")


# Registrar alumno
@app.route("/api/students", methods=["POST"])
def register_student():

    data = request.get_json()
    connection = get_connection()

    try:
        connection.execute(
            "INSERT INTO students (name, surname, dni) "
            "VALUES (?, ?, ?)",
            (data["name"], data["surname"], data["dni"])
        )

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Alumno registrado correctamente."
        })

    except sqlite3.IntegrityError:

        return jsonify({
            "success": False,
            "message": "El DNI ya se encuentra registrado."
        })

    finally:
        connection.close()


# Registrar asistencia
@app.route("/api/attendance", methods=["POST"])
def register_attendance():

    data = request.get_json()
    connection = get_connection()

    try:
        student = connection.execute(
            "SELECT id FROM students WHERE dni = ?",
            (data["dni"],)
        ).fetchone()

        if student is None:

            return jsonify({
                "success": False,
                "message": "Alumno no encontrado."
            })

        date = datetime.now().strftime("%Y-%m-%d")
        time = datetime.now().strftime("%H:%M:%S")

        connection.execute(
            "INSERT INTO attendance "
            "(student_id, date, time, status) "
            "VALUES (?, ?, ?, ?)",
            (student["id"], date, time, data["status"])
        )

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Asistencia registrada correctamente."
        })

    finally:
        connection.close()


# Consultar informe individual
@app.route("/api/reports/<dni>", methods=["GET"])
def get_report(dni):

    connection = get_connection()

    try:
        records = connection.execute("""
            SELECT students.name,
                   students.surname,
                   students.dni,
                   attendance.date,
                   attendance.time,
                   attendance.status
            FROM attendance
            INNER JOIN students
                ON students.id = attendance.student_id
            WHERE students.dni = ?
            ORDER BY attendance.date DESC,
                     attendance.time DESC
        """, (dni,)).fetchall()

        return jsonify([dict(record) for record in records])

    finally:
        connection.close()


if __name__ == "__main__":
    app.run()
