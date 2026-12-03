
# Sistema de Asistencia - SCM

## Descripción

Sistema de gestión de asistencia de alumnos desarrollado
mediante Vibecoding, utilizando inteligencia artificial
como herramienta de generación de código.

El objetivo de esta práctica es identificar problemas
de calidad en el software generado por IA y realizar
las correcciones correspondientes.

## Tecnologías utilizadas

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Git y GitHub

## Funcionalidades

- Registro de alumnos mediante DNI.
- Registro de asistencia.
- Registro de presentes, tardanzas y ausencias.
- Consulta de informes individuales.

## Mejoras realizadas

### Mejora 1: Validación de datos

Se incorporó una validación del DNI desde el backend,
permitiendo únicamente entre 7 y 8 dígitos numéricos.

### Mejora 2: Control de asistencias duplicadas

Se incorporó una verificación previa al registro
de asistencia para evitar registros duplicados
de un mismo alumno durante el mismo día.

### Mejora 3: Refactorización del código

Se separó la lógica de negocio de los endpoints
mediante la creación del archivo functions.py.

Esto mejora la organización, modularidad,
legibilidad y mantenibilidad del software.

## Comparación de calidad

| Indicador | Antes | Después |
|---|---|---|
| Validación del DNI | No | Sí |
| Control de duplicados | No | Sí, desde el backend |
| Separación de funciones | No | Sí |
| Funciones independientes | 0 | 6 |
| Mantenibilidad | Baja | Mejorada |

## Instalación

Crear un entorno virtual:

    python -m venv .venv

Activar el entorno virtual:

    .\.venv\Scripts\Activate.ps1

Instalar las dependencias:

    pip install -r requirements.txt

Ejecutar el sistema:

    python -m backend.main

Ingresar desde el navegador:

    http://127.0.0.1:5000

## Limitaciones actuales

- El sistema todavía no cuenta con autenticación.
- No posee roles ni permisos de usuarios.
- El control de duplicados todavía no está garantizado
  mediante una restricción de unicidad en SQLite.
- No cuenta con pruebas automatizadas.

## Conclusión

El desarrollo mediante inteligencia artificial permite
generar software rápidamente. Sin embargo, es necesario
evaluar el código, detectar defectos y aplicar buenas
prácticas para mejorar su calidad y mantenibilidad.
