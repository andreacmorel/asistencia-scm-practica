
import re
import sqlite3
from datetime import datetime

from backend.database import get_connection


# Validar DNI
def validate_dni(dni):
    return re.fullmatch(r"[0-9]{7,8}", dni) is not None


# Registrar alumno
def register_student(data):

    if not isinstance(data, dict):
        return {
            "success": False,
            "message": "Datos invalidos."
        }, 400

    name = str(data.get("name") or "").strip()
    surname = str(data.get("surname") or "").strip()
    dni = str(data.get("dni") or "").strip()

    if not name or not surname:
        return {
            "success": False,
            "message": "Debe completar todos los campos."
        }, 400

    if not validate_dni(dni):
        return {
            "success": False,
            "message": "El DNI debe contener 7 u 8 digitos."
        }, 400

    connection = get_connection()

    try:
        connection.execute(
            "INSERT INTO students (name, surname, dni) "
            "VALUES (?, ?, ?)",
            (name, surname, dni)
        )

        connection.commit()

        return {
            "success": True,
            "message": "Alumno registrado correctamente."
        }, 201

    except sqlite3.IntegrityError:
        return {
            "success": False,
            "message": "El DNI ya se encuentra registrado."
        }, 409

    finally:
        connection.close()


# Buscar alumno
def find_student(connection, dni):

    return connection.execute(
        "SELECT id FROM students WHERE dni = ?",
        (dni,)
    ).fetchone()


# Verificar asistencia duplicada
def attendance_exists(connection, student_id, date):

    return connection.execute(
        "SELECT id FROM attendance "
        "WHERE student_id = ? AND date = ?",
        (student_id, date)
    ).fetchone() is not None


# Registrar asistencia
def register_attendance(data):

    dni = data["dni"].strip()
    status = data["status"]

    connection = get_connection()

    try:
        student = find_student(connection, dni)

        if student is None:
            return {
                "success": False,
                "message": "Alumno no encontrado."
            }, 404

        now = datetime.now()
        date = now.strftime("%Y-%m-%d")
        time = now.strftime("%H:%M:%S")

        if attendance_exists(
            connection, student["id"], date
        ):
            return {
                "success": False,
                "message": (
                    "El alumno ya tiene asistencia registrada hoy."
                )
            }, 409

        connection.execute(
            "INSERT INTO attendance "
            "(student_id, date, time, status) "
            "VALUES (?, ?, ?, ?)",
            (student["id"], date, time, status)
        )

        connection.commit()

        return {
            "success": True,
            "message": "Asistencia registrada correctamente."
        }, 200

    finally:
        connection.close()


# Obtener informe individual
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

        return [dict(record) for record in records]

    finally:
        connection.close()
