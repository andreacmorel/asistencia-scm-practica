
import sqlite3
import re

from backend.database import get_connection


DAYS = (
    "Lunes",
    "Martes",
    "Miercoles",
    "Jueves",
    "Viernes",
    "Sabado",
    "Domingo",
)


def validate_time(value):
    return isinstance(value, str) and re.fullmatch(
        r"([01][0-9]|2[0-3]):[0-5][0-9]", value
    ) is not None


# Registrar horario
def register_schedule(data):

    if not isinstance(data, dict):
        return {
            "success": False,
            "message": "Datos invalidos."
        }, 400

    course_id = data.get("course_id")
    day = data.get("day")
    start_time = data.get("start_time")
    end_time = data.get("end_time")

    if type(course_id) is not int or course_id <= 0:
        return {
            "success": False,
            "message": "Debe seleccionar un curso."
        }, 400

    if day not in DAYS:
        return {
            "success": False,
            "message": "Debe seleccionar un dia valido."
        }, 400

    if not validate_time(start_time) or not validate_time(end_time):
        return {
            "success": False,
            "message": "El formato del horario es invalido."
        }, 400

    if start_time >= end_time:
        return {
            "success": False,
            "message": "La hora de entrada debe ser anterior a la salida."
        }, 400

    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        course = connection.execute(
            "SELECT id, teacher_id FROM courses "
            "WHERE id = ? AND active = 1",
            (course_id,)
        ).fetchone()

        if course is None:
            return {
                "success": False,
                "message": "El curso no existe o esta inactivo."
            }, 404

        # Verificar superposicion de horarios
        conflict = connection.execute("""
            SELECT schedules.id
            FROM schedules
            INNER JOIN courses
                ON schedules.course_id = courses.id
            WHERE schedules.day = ?
              AND (
                  schedules.course_id = ?
                  OR (
                      courses.teacher_id = ?
                      AND courses.active = 1
                  )
              )
              AND schedules.start_time < ?
              AND schedules.end_time > ?
        """, (
            day,
            course_id,
            course["teacher_id"],
            end_time,
            start_time
        )).fetchone()

        if conflict is not None:
            return {
                "success": False,
                "message": "Existe una superposicion de horarios."
            }, 409

        connection.execute("""
            INSERT INTO schedules
                (course_id, day, start_time, end_time)
            VALUES (?, ?, ?, ?)
        """, (course_id, day, start_time, end_time))

        connection.commit()

        return {
            "success": True,
            "message": "Horario registrado correctamente."
        }, 201

    except sqlite3.IntegrityError:
        connection.rollback()

        return {
            "success": False,
            "message": "No se pudo registrar el horario."
        }, 409

    finally:
        connection.close()


# Listar horarios
def get_schedules():

    connection = get_connection()

    try:
        records = connection.execute("""
            SELECT schedules.id,
                   schedules.course_id,
                   schedules.day,
                   schedules.start_time,
                   schedules.end_time,
                   courses.name AS course_name,
                   courses.division,
                   teachers.name AS teacher_name,
                   teachers.surname AS teacher_surname
            FROM schedules
            INNER JOIN courses
                ON schedules.course_id = courses.id
            INNER JOIN teachers
                ON courses.teacher_id = teachers.id
            ORDER BY courses.name,
                     courses.division,
                     CASE schedules.day
                         WHEN 'Lunes' THEN 1
                         WHEN 'Martes' THEN 2
                         WHEN 'Miercoles' THEN 3
                         WHEN 'Jueves' THEN 4
                         WHEN 'Viernes' THEN 5
                         WHEN 'Sabado' THEN 6
                         WHEN 'Domingo' THEN 7
                     END,
                     schedules.start_time
        """).fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()
