
from backend.database import get_connection
from backend.functions import validate_dni


RISK_PERCENTAGE = 80


# Calcular porcentaje de asistencia
def calculate_percentage(present, late, absent):

    total = present + late + absent

    if total == 0:
        return 0

    return round((present + late) / total * 100, 2)


# Determinar estado del limite de faltas
def get_absence_status(absences, limit):

    if absences > limit:
        return "Limite superado"

    if absences == limit:
        return "Limite alcanzado"

    if absences > 0 and absences * 100 >= limit * RISK_PERCENTAGE:
        return "En riesgo"

    return "Dentro del limite"


# Obtener resumen de asistencias
def get_summary(records):

    present = sum(record["present"] for record in records)
    late = sum(record["late"] for record in records)
    absent = sum(record["absent"] for record in records)

    return {
        "present": present,
        "late": late,
        "absent": absent,
        "total": present + late + absent,
        "percentage": calculate_percentage(
            present, late, absent
        )
    }


# Consultar asistencias agrupadas por alumno y curso
def get_attendance_summary(user_id, role, dni=None):

    if role not in ("admin", "teacher"):
        return []

    connection = get_connection()

    try:

        query = """
            SELECT students.id AS student_id,
                   students.name,
                   students.surname,
                   students.dni,
                   courses.id AS course_id,
                   courses.name AS course_name,
                   courses.division,
                   courses.absence_limit,

                   SUM(
                       CASE WHEN attendance.status = 'Presente'
                       THEN 1 ELSE 0 END
                   ) AS present,

                   SUM(
                       CASE WHEN attendance.status = 'Tardanza'
                       THEN 1 ELSE 0 END
                   ) AS late,

                   SUM(
                       CASE WHEN attendance.status = 'Ausente'
                       THEN 1 ELSE 0 END
                   ) AS absent

            FROM enrollments

            INNER JOIN students
                ON enrollments.student_id = students.id

            INNER JOIN courses
                ON enrollments.course_id = courses.id

            INNER JOIN teachers
                ON courses.teacher_id = teachers.id

            LEFT JOIN attendance
                ON attendance.student_id = students.id
                AND attendance.course_id = courses.id

            WHERE 1 = 1
        """

        parameters = []

        # Restringir los cursos segun el docente
        if role == "teacher":
            query += " AND teachers.user_id = ?"
            parameters.append(user_id)

        # Filtrar por DNI
        if dni is not None:
            query += " AND students.dni = ?"
            parameters.append(dni)

        query += """
            GROUP BY students.id, courses.id
            ORDER BY students.surname,
                     students.name,
                     courses.name,
                     courses.division
        """

        records = connection.execute(
            query, parameters
        ).fetchall()

        results = []

        for record in records:

            item = dict(record)

            item["total"] = (
                item["present"]
                + item["late"]
                + item["absent"]
            )

            item["percentage"] = calculate_percentage(
                item["present"],
                item["late"],
                item["absent"]
            )

            item["absence_status"] = get_absence_status(
                item["absent"],
                item["absence_limit"]
            )

            item["remaining_absences"] = max(
                item["absence_limit"] - item["absent"],
                0
            )

            results.append(item)

        return results

    finally:
        connection.close()


# Generar informe individual
def get_individual_report(dni, user_id, role):

    if role not in ("admin", "teacher"):
        return {
            "success": False,
            "message": "Acceso denegado."
        }, 403

    if not isinstance(dni, str) or not validate_dni(dni.strip()):
        return {
            "success": False,
            "message": "El DNI ingresado es invalido."
        }, 400

    records = get_attendance_summary(
        user_id,
        role,
        dni.strip()
    )

    if not records:
        return {
            "success": False,
            "message": "No se encontraron alumnos o cursos disponibles."
        }, 404

    student = {
        "name": records[0]["name"],
        "surname": records[0]["surname"],
        "dni": records[0]["dni"]
    }

    return {
        "success": True,
        "student": student,
        "summary": get_summary(records),
        "courses": records
    }, 200


# Generar informe general
def get_general_report(user_id, role):

    if role not in ("admin", "teacher"):
        return {
            "success": False,
            "message": "Acceso denegado."
        }, 403

    records = get_attendance_summary(user_id, role)

    summary = get_summary(records)

    # Cantidad de alumnos
    summary["students"] = len({
        record["student_id"]
        for record in records
    })

    # Cantidad de cursos
    summary["courses"] = len({
        record["course_id"]
        for record in records
    })

    # Inscripciones en riesgo
    summary["at_risk"] = sum(
        record["absence_status"] == "En riesgo"
        for record in records
    )

    # Inscripciones que alcanzaron el limite
    summary["limit_reached"] = sum(
        record["absent"] == record["absence_limit"]
        for record in records
    )

    # Inscripciones que superaron el limite
    summary["limit_exceeded"] = sum(
        record["absent"] > record["absence_limit"]
        for record in records
    )

    return {
        "success": True,
        "summary": summary,
        "records": records
    }, 200
