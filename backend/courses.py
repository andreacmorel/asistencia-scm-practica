
import sqlite3

from backend.database import get_connection


# Registrar curso
def register_course(data):

    if not isinstance(data, dict):
        return {
            "success": False,
            "message": "Datos invalidos."
        }, 400

    name = data.get("name", "")
    division = data.get("division", "")

    if not isinstance(name, str) or not isinstance(division, str):
        return {
            "success": False,
            "message": "Datos invalidos."
        }, 400

    name = name.strip()
    division = division.strip().upper()

    teacher_id = data.get("teacher_id")
    absence_limit = data.get("absence_limit", 5)

    if not name or not division:
        return {
            "success": False,
            "message": "Debe completar todos los campos."
        }, 400

    if type(teacher_id) is not int or teacher_id <= 0:
        return {
            "success": False,
            "message": "Debe seleccionar un docente."
        }, 400

    if type(absence_limit) is not int or absence_limit <= 0:
        return {
            "success": False,
            "message": "El limite de faltas debe ser mayor que cero."
        }, 400

    connection = get_connection()

    try:

        teacher = connection.execute(
            "SELECT id FROM teachers WHERE id = ?",
            (teacher_id,)
        ).fetchone()

        if teacher is None:
            return {
                "success": False,
                "message": "El docente seleccionado no existe."
            }, 404

        connection.execute("""
            INSERT INTO courses
                (name, division, teacher_id, absence_limit)
            VALUES (?, ?, ?, ?)
        """, (name, division, teacher_id, absence_limit))

        connection.commit()

        return {
            "success": True,
            "message": "Curso registrado correctamente."
        }, 201

    except sqlite3.IntegrityError:
        connection.rollback()

        return {
            "success": False,
            "message": "No se pudo registrar el curso. Verifique los datos."
        }, 409

    finally:
        connection.close()


# Listar cursos
def get_courses():

    connection = get_connection()

    try:

        records = connection.execute("""
            SELECT courses.id,
                   courses.name,
                   courses.division,
                   courses.teacher_id,
                   courses.absence_limit,
                   courses.active,
                   teachers.name AS teacher_name,
                   teachers.surname AS teacher_surname
            FROM courses
            INNER JOIN teachers
                ON courses.teacher_id = teachers.id
            ORDER BY courses.name, courses.division
        """).fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()
