
# Sistema de Asistencia - SCM

## Descripción

Sistema web de gestión y control de asistencia académica,
desarrollado para la asignatura SCM mediante Vibecoding.

## Tecnologías utilizadas

- Python
- Flask
- SQLite
- HTML5
- CSS3
- JavaScript
- Git y GitHub
- Pytest
- Flake8
- Autopep8
- GitHub Actions

## Funcionalidades

- Sistema multiusuario.
- Autenticación mediante usuario y contraseña.
- Roles de administrador y docente.
- Registro de alumnos.
- Registro de docentes.
- Gestión de cursos y horarios.
- Inscripción de alumnos a cursos.
- Registro de asistencias por curso.
- Control de asistencias duplicadas.
- Control del límite de faltas.
- Advertencia preventiva al alcanzar el 80% del límite.
- Informes individuales y generales.
- Cálculo del porcentaje de asistencia.
- Control de permisos según el usuario.

## Seguridad

- Contraseñas almacenadas mediante hash.
- Protección CSRF.
- Control de acceso mediante roles.
- Validación de datos.
- Variables de entorno.

## Instalación

Clonar el repositorio:

    git clone https://github.com/andreacmorel/asistencia-scm-practica.git

Ingresar al proyecto:

    cd asistencia-scm-practica

Crear el entorno virtual:

    python -m venv .venv

Activar el entorno virtual en Windows:

    .venv\Scripts\Activate.ps1

Instalar dependencias:

    python -m pip install -r requirements.txt

Crear un archivo .env con la variable SECRET_KEY.
Utilizar una clave privada y segura.

Crear un usuario administrador:

    python -m flask --app backend.main create-admin

Ejecutar el sistema:

    python -m backend.main

Acceder desde el navegador:

    http://127.0.0.1:5000

## Estructura del proyecto

    backend/
        database.py
        functions.py
        main.py
        security.py
        teachers.py
        courses.py
        schedules.py
        enrollments.py
        attendance.py
        reports.py

    frontend/
        index.html
        login.html
        app.js
        login.js
        styles.css

    tests/
        conftest.py
        test_system.py

    .github/
        workflows/
            tests.yml

    requirements.txt
    README.md
    CHANGELOG.md
    .gitignore

## Pruebas automatizadas

Ejecutar:

    python -m pytest -v

Resultado de las pruebas locales:

- 37 pruebas aprobadas.
- 0 pruebas fallidas.

Las pruebas utilizan una base de datos temporal,
sin modificar los registros reales del sistema.

## Buenas prácticas PEP 8

Formatear el código:

    python -m autopep8 --in-place --recursive backend tests

Verificar el código:

    python -m flake8 backend tests

Resultado local: sin errores detectados por Flake8.

## Integración continua

El proyecto incorpora un pipeline mediante GitHub Actions,
configurado para ejecutar las pruebas automatizadas y la
verificación de estilo en cada push y pull request.

## Control de versiones

Se utiliza Git para registrar los cambios y GitHub
como repositorio remoto.

El historial de modificaciones se encuentra en CHANGELOG.md.
