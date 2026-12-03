
from functools import wraps

from flask import jsonify
from flask_login import UserMixin, current_user
from werkzeug.security import (
    generate_password_hash,
    check_password_hash,
)

from backend.database import get_connection


class User(UserMixin):

    def __init__(self, user_id, username, role):
        self.id = user_id
        self.username = username
        self.role = role


# Crear usuario
def create_user(username, password, role):

    username = username.strip()

    if role not in ("admin", "teacher"):
        raise ValueError("Rol invalido.")

    if not username or len(password) < 8:
        raise ValueError("Usuario o contraseña invalidos.")

    password_hash = generate_password_hash(password)

    connection = get_connection()

    try:
        connection.execute(
            "INSERT INTO users "
            "(username, password_hash, role) "
            "VALUES (?, ?, ?)",
            (username, password_hash, role),
        )

        connection.commit()

    finally:
        connection.close()


# Recuperar usuario
def load_user(user_id):

    connection = get_connection()

    try:
        user = connection.execute(
            "SELECT id, username, role FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()

        if user is None:
            return None

        return User(
            user["id"],
            user["username"],
            user["role"],
        )

    finally:
        connection.close()


# Autenticar usuario
def authenticate_user(username, password):

    connection = get_connection()

    try:
        user = connection.execute(
            "SELECT * FROM users WHERE username = ?",
            (username.strip(),),
        ).fetchone()

        if user is None:
            return None

        if not check_password_hash(
            user["password_hash"], password
        ):
            return None

        return User(
            user["id"],
            user["username"],
            user["role"],
        )

    finally:
        connection.close()


# Controlar permisos
def role_required(role):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            if not current_user.is_authenticated:
                return jsonify({
                    "success": False,
                    "message": "Debe iniciar sesion."
                }), 401

            if current_user.role != role:
                return jsonify({
                    "success": False,
                    "message": "Acceso denegado."
                }), 403

            return function(*args, **kwargs)

        return wrapper

    return decorator
