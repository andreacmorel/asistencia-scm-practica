import pytest

from backend import database
from backend.security import create_user
from backend.functions import register_student
from backend.teachers import register_teacher
from backend.courses import register_course
from backend.enrollments import register_enrollment


@pytest.fixture(autouse=True)
def test_database(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database, "DATABASE", tmp_path / "test.db"
    )

    monkeypatch.setenv(
        "SECRET_KEY", "clave-exclusiva-para-tests"
    )

    database.init_database()


@pytest.fixture
def sample_data():

    create_user("admin_test", "Admin12345", "admin")

    result, status = register_student({
        "name": "Juan",
        "surname": "Perez",
        "dni": "40123456",
    })
    assert status == 201, result

    result, status = register_teacher({
        "name": "Maria",
        "surname": "Lopez",
        "dni": "30123456",
        "username": "docente_test",
        "password": "Docente123",
    })
    assert status == 201, result

    result, status = register_teacher({
        "name": "Ana",
        "surname": "Gomez",
        "dni": "30123457",
        "username": "otro_docente",
        "password": "Docente456",
    })
    assert status == 201, result

    result, status = register_course({
        "name": "Programacion",
        "division": "A",
        "teacher_id": 1,
        "absence_limit": 5,
    })
    assert status == 201, result

    result, status = register_course({
        "name": "Matematica",
        "division": "B",
        "teacher_id": 2,
        "absence_limit": 3,
    })
    assert status == 201, result

    result, status = register_enrollment({
        "student_id": 1,
        "course_id": 1,
    })
    assert status == 201, result

    result, status = register_enrollment({
        "student_id": 1,
        "course_id": 2,
    })
    assert status == 201, result

    return {
        "admin_id": 1,
        "teacher_id": 2,
        "student_id": 1,
        "course_id": 1,
    }
