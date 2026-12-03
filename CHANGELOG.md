## [2.2.0]

### Agregado
- Registro y listado de cursos.
- Asignacion de docentes a cursos.
- Configuracion del limite de faltas.
- Registro y listado de horarios.
- Validacion de superposicion de horarios.
- Selectores dinamicos de docentes y cursos.
- Control de permisos administrativos.git add backend frontend CHANGELOG.md


## [2.1.0]

### Agregado
- Registro y listado de docentes.
- Creacion automatica de cuentas de usuario.
- Relacion entre docentes y usuarios.
- Validacion de DNI y contraseñas.
- Control de permisos administrativos.

### Corregido
- Rutas del modulo de docentes.
- Manejo de errores en JavaScript.
- Proteccion CSRF en el registro de asistencias.

## [1.0.3]

### Modificado

- Creacion del archivo backend/functions.py.
- Separacion de la logica de negocio.
- Creacion de funciones reutilizables.
- Simplificacion de los endpoints en main.py.
- Conservacion de las funcionalidades existentes.


## [1.0.2]

### Corregido

- Control de asistencias duplicadas.
- Validación de asistencia por alumno y fecha.
- Prevención de registros contradictorios.
- Mejora de la fiabilidad e integridad de los datos.

### Calidad del software

- Mejora de la mantenibilidad.
- Mejora de la modularidad.
- Mejora de la legibilidad del codigo.
- Mayor facilidad para realizar pruebas unitarias.
# Changelog

Registro de modificaciones del sistema de asistencia.

## [1.0.1]

### Corregido

- Validación del formato del DNI.
- Validación de campos obligatorios.
- Manejo de datos inválidos.
- Mejora de la fiabilidad e integridad de los datos.

## [1.0.0]

### Agregado

- Sistema inicial generado mediante Vibecoding.
- Backend desarrollado con Python y Flask.
- Base de datos SQLite.
- Registro de alumnos.
- Registro de asistencia por DNI.
- Registro de presentes, tardanzas y ausencias.
- Informe individual por alumno.
- Interfaz con HTML, CSS y JavaScript.
