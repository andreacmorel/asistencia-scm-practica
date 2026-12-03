import os
import sqlite3
from pathlib import Path

import click
from dotenv import load_dotenv
from flask import Flask, jsonify, request, redirect
from flask_login import (
    LoginManager,
    current_user,
    login_user,
    logout_user,
    login_required,
)
from flask_wtf.csrf import CSRFProtect, generate_csrf

from backend.attendance import (
    register_course_attendance,
    get_available_courses,
)
from backend.courses import register_course, get_courses
from backend.database import init_database
from backend.enrollments import (
    get_students,
    register_enrollment,
    get_enrollments,
)
from backend.functions import register_student
from backend.reports import (
    get_individual_report,
    get_general_report,
)
from backend.schedules import register_schedule, get_schedules
from backend.security import (
    authenticate_user,
    create_user,
    load_user,
    role_required,
)
from backend.teachers import register_teacher, get_teachers
BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

app = Flask(
    __name__,
    static_folder=None,
)

app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

login_manager = LoginManager(app)
login_manager.user_loader(load_user)

csrf = CSRFProtect(app)

init_database()


# Acceso no autorizado
@login_manager.unauthorized_handler
def unauthorized():
    if request.path.startswith("/api/"):
        return jsonify({
            "success": False,
            "message": "Debe iniciar sesion."
        }), 401

    return redirect("/login")


# Archivos de estilos y JavaScript
@app.route("/assets/<filename>")
def assets(filename):
    from flask import send_from_directory

    if filename not in ("styles.css", "app.js", "login.js"):
        return "", 404

    return send_from_directory(
        BASE_DIR / "frontend", filename
    )


# Pagina de inicio de sesion
@app.route("/login")
def login_page():
    from flask import send_from_directory

    if current_user.is_authenticated:
        return redirect("/")

    return send_from_directory(
        BASE_DIR / "frontend", "login.html"
    )


# Token de seguridad
@app.route("/api/csrf")
def csrf_token():
    return jsonify({"csrf_token": generate_csrf()})


# Inicio de sesion
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "message": "Datos invalidos."
        }), 400

    username = data.get("username", "")
    password = data.get("password", "")

    if not isinstance(username, str) or not isinstance(
        password, str
    ):
        return jsonify({
            "success": False,
            "message": "Datos invalidos."
        }), 400

    user = authenticate_user(username, password)

    if user is None:
        return jsonify({
            "success": False,
            "message": "Usuario o contraseña incorrectos."
        }), 401

    login_user(user)

    return jsonify({
        "success": True,
        "message": "Sesion iniciada correctamente."
    })


# Cerrar sesion
@app.route("/api/logout", methods=["POST"])
@login_required
def logout():
    logout_user()

    return jsonify({"success": True})


# Consultar usuario actual
@app.route("/api/me")
@login_required
def me():
    return jsonify({
        "username": current_user.username,
        "role": current_user.role,
    })


# Pagina principal
@app.route("/")
@login_required
def index():
    from flask import send_from_directory

    return send_from_directory(
        BASE_DIR / "frontend", "index.html"
    )


# Registrar alumno
@app.route("/api/students", methods=["POST"])
@role_required("admin")
def students():
    data = request.get_json(silent=True)
    result, status = register_student(data)

    return jsonify(result), status


# Registrar asistencia por curso
@app.route("/api/attendance", methods=["POST"])
@login_required
def attendance():
    data = request.get_json(silent=True)

    result, status = register_course_attendance(
        data,
        current_user.id,
        current_user.role,
    )

    return jsonify(result), status


# Informe individual
@app.route("/api/reports/<dni>", methods=["GET"])
@login_required
def reports(dni):
    result, status = get_individual_report(
        dni,
        current_user.id,
        current_user.role,
    )

    return jsonify(result), status


# Informe general
@app.route("/api/reports/general", methods=["GET"])
@login_required
def general_report():
    result, status = get_general_report(
        current_user.id,
        current_user.role,
    )

    return jsonify(result), status


# Crear administrador
@app.cli.command("create-admin")
@click.option("--username", prompt=True)
@click.password_option()
def create_admin(username, password):
    try:
        create_user(username, password, "admin")
        click.echo("Administrador creado correctamente.")

    except sqlite3.IntegrityError:
        click.echo("El usuario ya existe.")

    except ValueError as error:
        click.echo(str(error))


# Registrar docente
@app.route("/api/teachers", methods=["POST"])
@role_required("admin")
def teachers():
    data = request.get_json(silent=True)
    result, status = register_teacher(data)

    return jsonify(result), status


# Listar docentes
@app.route("/api/teachers", methods=["GET"])
@role_required("admin")
def teachers_list():
    return jsonify(get_teachers())


# Registrar curso
@app.route("/api/courses", methods=["POST"])
@role_required("admin")
def courses():
    data = request.get_json(silent=True)
    result, status = register_course(data)

    return jsonify(result), status


# Listar cursos
@app.route("/api/courses", methods=["GET"])
@role_required("admin")
def courses_list():
    return jsonify(get_courses())


# Registrar horario
@app.route("/api/schedules", methods=["POST"])
@role_required("admin")
def schedules():
    data = request.get_json(silent=True)
    result, status = register_schedule(data)

    return jsonify(result), status


# Listar horarios
@app.route("/api/schedules", methods=["GET"])
@role_required("admin")
def schedules_list():
    return jsonify(get_schedules())


# Listar alumnos
@app.route("/api/students", methods=["GET"])
@role_required("admin")
def students_list():
    return jsonify(get_students())


# Registrar inscripcion
@app.route("/api/enrollments", methods=["POST"])
@role_required("admin")
def enrollments():
    data = request.get_json(silent=True)
    result, status = register_enrollment(data)

    return jsonify(result), status


# Listar inscripciones
@app.route("/api/enrollments", methods=["GET"])
@role_required("admin")
def enrollments_list():
    return jsonify(get_enrollments())


# Consultar cursos disponibles segun el usuario
@app.route("/api/available-courses", methods=["GET"])
@login_required
def available_courses():
    courses = get_available_courses(
        current_user.id,
        current_user.role,
    )

    return jsonify(courses)


if __name__ == "__main__":
    app.run()
