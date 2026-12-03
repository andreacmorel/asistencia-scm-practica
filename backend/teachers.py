
import sqlite3

from werkzeug.security import generate_password_hash

from backend.database import get_connection
from backend.functions import validate_dni


def register_teacher(data):

    if not isinstance(data, dict):
        return {
            "success": False,
            "message": "Datos invalidos."
        }, 400

    fields = ("name", "surname", "dni", "username", "password")

    if any(not isinstance(data.get(field), str) for field in fields):
        return {
            "success": False,
            "message": "Debe completar todos los campos."
        }, 400

    name = data["name"].strip()
    surname = data["surname"].strip()
    dni = data["dni"].strip()
    username = data["username"].strip()
    password = data["password"]

    if not all((name, surname, dni, username, password)):
        return {
            "success": False,
            "message": "Debe completar todos los campos."
        }, 400

    if not validate_dni(dni):
        return {
            "success": False,
            "message": "El DNI debe contener 7 u 8 digitos."
        }, 400

    if len(password) < 8:
        return {
            "success": False,
            "message": "La contraseña debe tener al menos 8 caracteres."
        }, 400

    password_hash = generate_password_hash(password)

    connection = get_connection()

    try:
        cursor = connection.execute(
            "INSERT INTO users "
            "(username, password_hash, role) "
            "VALUES (?, ?, ?)",
            (username, password_hash, "teacher")
        )

        user_id = cursor.lastrowid

        connection.execute(
            "INSERT INTO teachers "
            "(name, surname, dni, user_id) "
            "VALUES (?, ?, ?, ?)",
            (name, surname, dni, user_id)
        )

        connection.commit()

        return {
            "success": True,
            "message": "Docente registrado correctamente."
        }, 201

    except sqlite3.IntegrityError:
        connection.rollback()

        return {
            "success": False,
            "message": "El DNI o usuario ya se encuentra registrado."
        }, 409

    finally:
        connection.close()


def get_teachers():

    connection = get_connection()

    try:
        records = connection.execute("""
            SELECT teachers.id,
                   teachers.name,
                   teachers.surname,
                   teachers.dni,
                   users.username
            FROM teachers
            INNER JOIN users
                ON teachers.user_id = users.id
            ORDER BY teachers.surname
        """).fetchall()

        return [dict(record) for record in records]

    finally:
        connection.close()
