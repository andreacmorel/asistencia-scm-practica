
from datetime import datetime, timedelta

import pytest

from backend.database import get_connection
from backend.functions import validate_dni, register_student
from backend.security import create_user, authenticate_user
from backend.teachers import register_teacher, get_teachers
from backend.courses import register_course, get_courses
from backend.schedules import (
    validate_time,
    register_schedule,
    get_schedules,
)
from backend.enrollments import (
    get_students,
    register_enrollment,
    get_enrollments,
)
from backend.attendance import (
    register_course_attendance,
    get_available_courses,
)
from backend.reports import (
    calculate_percentage,
    get_absence_status,
    get_individual_report,
    get_general_report,
)


# BASE DE DATOS

def test_database_tables():
    connection = get_connection()

    try:
        tables = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type='table'"
            )
        }

        expected = {
            "users",
            "students",
            "teachers",
            "courses",
            "schedules",
            "enrollments",
            "attendance",
        }

        assert expected.issubset(tables)

    finally:
        connection.close()


# ALUMNOS

@pytest.mark.parametrize("dni", ["1234567", "40123456"])
def test_valid_dni(dni):
    assert validate_dni(dni)


@pytest.mark.parametrize("dni", ["123", "abcdefgh", "123456789"])
def test_invalid_dni(dni):
    assert not validate_dni(dni)


def test_register_student():
    result, status = register_student({
        "name": "Juan",
        "surname": "Perez",
        "dni": "40123456",
    })

    assert status == 201
    assert result["success"]
    assert len(get_students()) == 1


def test_duplicate_student(sample_data):
    result, status = register_student({
        "name": "Juan",
        "surname": "Perez",
        "dni": "40123456",
    })

    assert status == 409
    assert not result["success"]


# USUARIOS Y SEGURIDAD

def test_authentication():
    create_user("usuario_test", "Password123", "admin")

    user = authenticate_user(
        "usuario_test", "Password123"
    )

    assert user is not None
    assert user.role == "admin"


def test_wrong_password():
    create_user("usuario_test", "Password123", "admin")

    assert authenticate_user(
        "usuario_test", "incorrecta"
    ) is None


def test_password_hash():
    create_user("usuario_test", "Password123", "admin")

    connection = get_connection()

    try:
        user = connection.execute(
            "SELECT password_hash FROM users"
        ).fetchone()

        assert user["password_hash"] != "Password123"

    finally:
        connection.close()


# DOCENTES

def test_register_teacher():
    result, status = register_teacher({
        "name": "Maria",
        "surname": "Lopez",
        "dni": "30123456",
        "username": "docente_test",
        "password": "Docente123",
    })

    assert status == 201
    assert result["success"]
    assert len(get_teachers()) == 1

    user = authenticate_user(
        "docente_test", "Docente123"
    )

    assert user.role == "teacher"


def test_duplicate_teacher(sample_data):
    result, status = register_teacher({
        "name": "Maria",
        "surname": "Lopez",
        "dni": "30123456",
        "username": "nuevo_docente",
        "password": "Docente123",
    })

    assert status == 409
    assert not result["success"]


# CURSOS

def test_register_course(sample_data):
    result, status = register_course({
        "name": "Ingles",
        "division": "C",
        "teacher_id": 1,
        "absence_limit": 4,
    })

    assert status == 201
    assert result["success"]
    assert len(get_courses()) == 3


def test_invalid_absence_limit(sample_data):
    result, status = register_course({
        "name": "Ingles",
        "division": "C",
        "teacher_id": 1,
        "absence_limit": 0,
    })

    assert status == 400
    assert not result["success"]


# HORARIOS

def test_validate_time():
    assert validate_time("08:30")
    assert not validate_time("25:00")


def test_register_schedule(sample_data):
    result, status = register_schedule({
        "course_id": 1,
        "day": "Lunes",
        "start_time": "08:00",
        "end_time": "10:00",
    })

    assert status == 201
    assert result["success"]
    assert len(get_schedules()) == 1


def test_overlapping_schedule(sample_data):
    register_schedule({
        "course_id": 1,
        "day": "Lunes",
        "start_time": "08:00",
        "end_time": "10:00",
    })

    result, status = register_schedule({
        "course_id": 1,
        "day": "Lunes",
        "start_time": "09:00",
        "end_time": "11:00",
    })

    assert status == 409
    assert not result["success"]


# INSCRIPCIONES

def test_enrollments(sample_data):
    assert len(get_enrollments()) == 2


def test_duplicate_enrollment(sample_data):
    result, status = register_enrollment({
        "student_id": 1,
        "course_id": 1,
    })

    assert status == 409
    assert not result["success"]


def test_nonexistent_student(sample_data):
    result, status = register_enrollment({
        "student_id": 999,
        "course_id": 1,
    })

    assert status == 404
    assert not result["success"]


# ASISTENCIAS

def test_register_attendance(sample_data):
    result, status = register_course_attendance({
        "dni": "40123456",
        "course_id": 1,
        "status": "Ausente",
    }, 1, "admin")

    assert status == 201
    assert result["success"]
    assert result["absences"] == 1


def test_duplicate_attendance(sample_data):
    data = {
        "dni": "40123456",
        "course_id": 1,
        "status": "Presente",
    }

    register_course_attendance(data, 1, "admin")

    result, status = register_course_attendance(
        data, 1, "admin"
    )

    assert status == 409
    assert not result["success"]


def test_attendance_different_courses(sample_data):
    for course_id in (1, 2):
        result, status = register_course_attendance({
            "dni": "40123456",
            "course_id": course_id,
            "status": "Presente",
        }, 1, "admin")

        assert status == 201
        assert result["success"]


def test_teacher_permissions(sample_data):
    result, status = register_course_attendance({
        "dni": "40123456",
        "course_id": 2,
        "status": "Presente",
    }, 2, "teacher")

    assert status == 403
    assert not result["success"]


def test_teacher_allowed_attendance(sample_data):
    result, status = register_course_attendance({
        "dni": "40123456",
        "course_id": 1,
        "status": "Presente",
    }, 2, "teacher")

    assert status == 201
    assert result["success"]


def test_available_courses(sample_data):
    courses = get_available_courses(2, "teacher")

    assert len(courses) == 1
    assert courses[0]["id"] == 1


# LIMITE DE FALTAS

@pytest.mark.parametrize("previous, exceeded", [
    (4, False),
    (5, True),
])
def test_absence_limit(sample_data, previous, exceeded):
    connection = get_connection()

    try:
        for day in range(1, previous + 1):

            date = (
                datetime.now() - timedelta(days=day)
            ).strftime("%Y-%m-%d")

            connection.execute("""
                INSERT INTO attendance (
                    student_id, course_id, date,
                    time, status, registered_by
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                1, 1, date, "08:00:00", "Ausente", 1
            ))

        connection.commit()

    finally:
        connection.close()

    result, status = register_course_attendance({
        "dni": "40123456",
        "course_id": 1,
        "status": "Ausente",
    }, 1, "admin")

    assert status == 201
    assert result["limit_reached"]
    assert result["limit_exceeded"] == exceeded


# INFORMES

def test_percentage():
    assert calculate_percentage(8, 1, 1) == 90.0
    assert calculate_percentage(0, 0, 0) == 0


def test_absence_status():
    assert get_absence_status(2, 5) == "Dentro del limite"
    assert get_absence_status(4, 5) == "En riesgo"
    assert get_absence_status(5, 5) == "Limite alcanzado"
    assert get_absence_status(6, 5) == "Limite superado"


def test_individual_report(sample_data):
    register_course_attendance({
        "dni": "40123456",
        "course_id": 1,
        "status": "Presente",
    }, 1, "admin")

    result, status = get_individual_report(
        "40123456", 1, "admin"
    )

    assert status == 200
    assert result["summary"]["present"] == 1
    assert result["summary"]["percentage"] == 100
    assert len(result["courses"]) == 2


def test_general_report(sample_data):
    result, status = get_general_report(1, "admin")

    assert status == 200
    assert result["summary"]["students"] == 1
    assert result["summary"]["courses"] == 2


def test_teacher_report_permissions(sample_data):
    result, status = get_general_report(2, "teacher")

    assert status == 200
    assert result["summary"]["courses"] == 1

    assert all(
        record["course_id"] == 1
        for record in result["records"]
    )


# RUTAS DE FLASK

def test_unauthorized_route():
    from backend.main import app

    client = app.test_client()

    response = client.get("/api/available-courses")

    assert response.status_code == 401


def test_csrf_protection():
    from backend.main import app

    client = app.test_client()

    response = client.post(
        "/api/login",
        json={
            "username": "admin",
            "password": "password",
        },
    )

    assert response.status_code == 400


def test_teacher_admin_route(sample_data):
    from backend.main import app

    client = app.test_client()

    token = client.get("/api/csrf").get_json()["csrf_token"]

    response = client.post(
        "/api/login",
        json={
            "username": "docente_test",
            "password": "Docente123",
        },
        headers={"X-CSRFToken": token},
    )

    assert response.status_code == 200

    assert client.get("/api/students").status_code == 403
    assert client.get("/api/available-courses").status_code == 200
    assert client.get("/api/reports/general").status_code == 200
