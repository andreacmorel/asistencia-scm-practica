
import sqlite3
from datetime import datetime

from backend.database import get_connection
from backend.functions import validate_dni


VALID_STATUS = ("Presente", "Tardanza", "Ausente")


# Verificar permisos sobre un curso
def can_access_course(connection, course_id, user_id, role):

    if role == "admin":
        return True

    if role != "teacher":
        return False

    record = connection.execute("""
        SELECT courses.id
        FROM courses
        INNER JOIN teachers
            ON courses.teacher_id = teachers.id
        WHERE courses.id = ?
          AND teachers.user_id = ?
    """, (course_id, user_id)).fetchone()

    return record is not None


# Consultar cursos disponibles segun el usuario
def get_available_courses(user_id, role):

    connection = get_connection()

    try:
        query = """
            SELECT courses.id,
                   courses.name,
                   courses.division,
                   courses.absence_limit
            FROM courses
            INNER JOIN teachers
                ON courses.teacher_id = teachers.id
            WHERE courses.active = 1
        """

        parameters = ()

        if role == "teacher":
            query += " AND teachers.user_id = ?"
            parameters = (user_id,)

        elif role != "admin":
            return []

        query += " ORDER BY courses.name, courses.division"

        records = connection.execute(
            query, parameters
        ).fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()


# Contabilizar faltas por alumno y curso
def count_absences(connection, student_id, course_id):

    record = connection.execute("""
        SELECT COUNT(*) AS total
        FROM attendance
        WHERE student_id = ?
          AND course_id = ?
          AND status = 'Ausente'
    """, (student_id, course_id)).fetchone()

    return record["total"]


# Registrar asistencia por curso
def register_course_attendance(data, user_id, role):

    if not isinstance(data, dict):
        return {
            "success": False,
            "message": "Datos invalidos."
        }, 400

    dni = data.get("dni")
    course_id = data.get("course_id")
    status = data.get("status")

    if not isinstance(dni, str) or not validate_dni(dni.strip()):
        return {
            "success": False,
            "message": "El DNI ingresado es invalido."
        }, 400

    dni = dni.strip()

    if type(course_id) is not int or course_id <= 0:
        return {
            "success": False,
            "message": "Debe seleccionar un curso."
        }, 400

    if status not in VALID_STATUS:
        return {
            "success": False,
            "message": "Estado de asistencia invalido."
        }, 400

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        course = connection.execute("""
            SELECT id, absence_limit
            FROM courses
            WHERE id = ? AND active = 1
        """, (course_id,)).fetchone()

        if course is None:
            return {
                "success": False,
                "message": "El curso no existe o esta inactivo."
            }, 404

        if not can_access_course(
            connection, course_id, user_id, role
        ):
            return {
                "success": False,
                "message": "No tiene permisos sobre este curso."
            }, 403

        student = connection.execute("""
            SELECT id
            FROM students
            WHERE dni = ?
        """, (dni,)).fetchone()

        if student is None:
            return {
                "success": False,
                "message": "El alumno no existe."
            }, 404

        student_id = student["id"]

        enrollment = connection.execute("""
            SELECT id
            FROM enrollments
            WHERE student_id = ?
              AND course_id = ?
        """, (student_id, course_id)).fetchone()

        if enrollment is None:
            return {
                "success": False,
                "message": "El alumno no esta inscrito en este curso."
            }, 400

        now = datetime.now()
        date = now.strftime("%Y-%m-%d")
        time = now.strftime("%H:%M:%S")

        existing = connection.execute("""
            SELECT id
            FROM attendance
            WHERE student_id = ?
              AND course_id = ?
              AND date = ?
        """, (student_id, course_id, date)).fetchone()

        if existing is not None:
            return {
                "success": False,
                "message": "La asistencia de hoy ya fue registrada."
            }, 409

        connection.execute("""
            INSERT INTO attendance (
                student_id,
                course_id,
                date,
                time,
                status,
                registered_by
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            student_id,
            course_id,
            date,
            time,
            status,
            user_id
        ))

        absences = count_absences(
            connection, student_id, course_id
        )

        limit = course["absence_limit"]

        message = "Asistencia registrada correctamente."

        if absences > limit:
            message += " El alumno supero el limite de faltas."

        elif absences == limit:
            message += " El alumno alcanzo el limite de faltas."

        connection.commit()

        return {
            "success": True,
            "message": message,
            "absences": absences,
            "absence_limit": limit,
            "limit_reached": absences >= limit,
            "limit_exceeded": absences > limit
        }, 201

    except sqlite3.IntegrityError:
        connection.rollback()

        return {
            "success": False,
            "message": "No se pudo registrar la asistencia."
        }, 409

    finally:
        connection.close()
