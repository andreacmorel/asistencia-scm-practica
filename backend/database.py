
import sqlite3
from pathlib import Path


DATABASE = Path(__file__).resolve().parent.parent / "asistencia.db"


def get_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def init_database():
    connection = get_connection()

    # Tabla de usuarios
    connection.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            CHECK (role IN ('admin', 'teacher'))
        )
    """)

    # Tabla de alumnos
    connection.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            surname TEXT NOT NULL,
            dni TEXT UNIQUE NOT NULL
        )
    """)

    # Tabla de asistencias
    connection.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            status TEXT NOT NULL,
            FOREIGN KEY (student_id) REFERENCES students(id)
        )
    """)

    # Tabla de docentes
    connection.execute("""
        CREATE TABLE IF NOT EXISTS teachers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            surname TEXT NOT NULL,
            dni TEXT UNIQUE NOT NULL,
            user_id INTEGER UNIQUE NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Tabla de cursos
    connection.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            division TEXT NOT NULL,
            teacher_id INTEGER NOT NULL,
            absence_limit INTEGER NOT NULL DEFAULT 5,
            active INTEGER NOT NULL DEFAULT 1,
            CHECK (absence_limit > 0),
            CHECK (active IN (0, 1)),
            UNIQUE (name, division),
            FOREIGN KEY (teacher_id) REFERENCES teachers(id)
        )
    """)

    # Tabla de horarios
    connection.execute("""
        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_id INTEGER NOT NULL,
            day TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            CHECK (day IN (
                'Lunes',
                'Martes',
                'Miercoles',
                'Jueves',
                'Viernes',
                'Sabado',
                'Domingo'
            )),
            CHECK (start_time < end_time),
            UNIQUE (course_id, day, start_time),
            FOREIGN KEY (course_id) REFERENCES courses(id)
        )
    """)

    # Tabla de inscripciones
    connection.execute("""
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            enrollment_date TEXT NOT NULL
                DEFAULT CURRENT_DATE,
            UNIQUE (student_id, course_id),
            FOREIGN KEY (student_id) REFERENCES students(id),
            FOREIGN KEY (course_id) REFERENCES courses(id)
        )
    """)

    # Actualizar estructura de asistencias
    columns = {
        row["name"]
        for row in connection.execute(
            "PRAGMA table_info(attendance)"
        ).fetchall()
    }

    if "course_id" not in columns:
        connection.execute("""
            ALTER TABLE attendance
            ADD COLUMN course_id INTEGER
            REFERENCES courses(id)
        """)

    if "registered_by" not in columns:
        connection.execute("""
            ALTER TABLE attendance
            ADD COLUMN registered_by INTEGER
            REFERENCES users(id)
        """)

    # Evitar asistencias duplicadas por alumno, curso y fecha
    connection.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        unique_attendance_course_date
        ON attendance (student_id, course_id, date)
        WHERE course_id IS NOT NULL
    """)

    connection.commit()
    connection.close()
