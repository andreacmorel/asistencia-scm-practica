
from pathlib import Path

from flask import Flask, jsonify, request

from backend.database import init_database
from backend.functions import (
    register_student,
    register_attendance,
    get_report,
)


BASE_DIR = Path(__file__).resolve().parent.parent

app = Flask(
    __name__,
    static_folder=str(BASE_DIR / "frontend"),
    static_url_path=""
)

init_database()


# Pagina principal
@app.route("/")
def index():
    return app.send_static_file("index.html")


# Registrar alumno
@app.route("/api/students", methods=["POST"])
def students():

    data = request.get_json(silent=True)
    result, status = register_student(data)

    return jsonify(result), status


# Registrar asistencia
@app.route("/api/attendance", methods=["POST"])
def attendance():

    data = request.get_json()
    result, status = register_attendance(data)

    return jsonify(result), status


# Consultar informe
@app.route("/api/reports/<dni>", methods=["GET"])
def reports(dni):

    return jsonify(get_report(dni))


if __name__ == "__main__":
    app.run()
