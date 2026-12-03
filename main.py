
import sqlite3
from datetime import datetime

from flask import Flask, render_template, request

from settings.database import conectar, crear_tablas


app = Flask(
    __name__,
    template_folder="templates",
    static_folder="frontend",
)


@app.route("/", methods=["GET", "POST"])
def index():

    mensaje = ""
    informe = []

    if request.method == "POST":

        conexion = conectar()
        accion = request.form.get("accion")

        # Registrar alumno
        if accion == "registrar_alumno":

            nombre = request.form["nombre"]
            apellido = request.form["apellido"]
            dni = request.form["dni"]

            try:
                conexion.execute(
                    "INSERT INTO alumnos "
                    "(nombre, apellido, dni) "
                    "VALUES (?, ?, ?)",
                    (nombre, apellido, dni)
                )

                conexion.commit()

                mensaje = "Alumno registrado correctamente."

            except sqlite3.IntegrityError:
                mensaje = "El DNI ya se encuentra registrado."

        # Registrar asistencia
        elif accion == "registrar_asistencia":

            dni = request.form["dni"]
            estado = request.form["estado"]

            alumno = conexion.execute(
                "SELECT id FROM alumnos WHERE dni = ?",
                (dni,)
            ).fetchone()

            if alumno:

                fecha = datetime.now().strftime("%Y-%m-%d")
                hora = datetime.now().strftime("%H:%M:%S")

                conexion.execute(
                    "INSERT INTO asistencias "
                    "(alumno_id, fecha, hora, estado) "
                    "VALUES (?, ?, ?, ?)",
                    (alumno[0], fecha, hora, estado)
                )

                conexion.commit()

                mensaje = "Asistencia registrada correctamente."

            else:
                mensaje = "Alumno no encontrado."

        # Consultar informe
        elif accion == "consultar_informe":

            dni = request.form["dni"]

            informe = conexion.execute("""
                SELECT alumnos.nombre,
                       alumnos.apellido,
                       asistencias.fecha,
                       asistencias.hora,
                       asistencias.estado
                FROM asistencias
                INNER JOIN alumnos
                ON alumnos.id = asistencias.alumno_id
                WHERE alumnos.dni = ?
                ORDER BY asistencias.fecha DESC
            """, (dni,)).fetchall()

            if not informe:
                mensaje = "No se encontraron registros."

        conexion.close()

    return render_template(
        "index.html",
        mensaje=mensaje,
        informe=informe
    )


if __name__ == "__main__":
    crear_tablas()
    app.run()
