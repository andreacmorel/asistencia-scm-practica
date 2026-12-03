
import sqlite3

from backend.database import get_connection


# Listar alumnos disponibles
def get_students():

    connection = get_connection()

    try:
        records = connection.execute("""
            SELECT id, name, surname, dni
            FROM students
            ORDER BY surname, name
        """).fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()


# Inscribir alumno a un curso
def register_enrollment(data):

    if not isinstance(data, dict):
        return {
            "success": False,
            "message": "Datos invalidos."
        }, 400

    student_id = data.get("student_id")
    course_id = data.get("course_id")

    if type(student_id) is not int or student_id <= 0:
        return {
            "success": False,
            "message": "Debe seleccionar un alumno."
        }, 400

    if type(course_id) is not int or course_id <= 0:
        return {
            "success": False,
            "message": "Debe seleccionar un curso."
        }, 400

    connection = get_connection()

    try:

        student = connection.execute(
            "SELECT id FROM students WHERE id = ?",
            (student_id,)
        ).fetchone()

        if student is None:
            return {
                "success": False,
                "message": "El alumno seleccionado no existe."
            }, 404

        course = connection.execute(
            "SELECT id FROM courses "
            "WHERE id = ? AND active = 1",
            (course_id,)
        ).fetchone()

        if course is None:
            return {
                "success": False,
                "message": "El curso no existe o esta inactivo."
            }, 404

        connection.execute("""
            INSERT INTO enrollments
                (student_id, course_id)
            VALUES (?, ?)
        """, (student_id, course_id))

        connection.commit()

        return {
            "success": True,
            "message": "Alumno inscrito correctamente."
        }, 201

    except sqlite3.IntegrityError:
        connection.rollback()

        return {
            "success": False,
            "message": "El alumno ya esta inscrito en el curso "
                       "o los datos no son validos."
        }, 409

    finally:
        connection.close()


# Listar inscripciones
def get_enrollments():

    connection = get_connection()

    try:
        records = connection.execute("""
            SELECT enrollments.id,
                   enrollments.student_id,
                   enrollments.course_id,
                   enrollments.enrollment_date,
                   students.name AS student_name,
                   students.surname AS student_surname,
                   students.dni,
                   courses.name AS course_name,
                   courses.division
            FROM enrollments
            INNER JOIN students
                ON enrollments.student_id = students.id
            INNER JOIN courses
                ON enrollments.course_id = courses.id
            ORDER BY courses.name,
                     courses.division,
                     students.surname
        """).fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()
