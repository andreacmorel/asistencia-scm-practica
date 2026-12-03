
# Changelog

Registro de modificaciones del sistema de asistencia.

## [2.5.0]

### Agregado
- 37 pruebas automatizadas mediante Pytest.
- Base de datos temporal para pruebas.
- Pipeline de integracion continua con GitHub Actions.
- Ejecucion automatica de pruebas en cada push.
- Verificacion automatica de estilo mediante Flake8.

### Mejorado
- Formato del codigo segun PEP 8.
- Organizacion y legibilidad del codigo.
- Documentacion del proyecto.
- Mantenibilidad del sistema.

### Corregido
- Codigo HTTP 201 en el registro exitoso de alumnos.

### Resultados locales
- 37 pruebas aprobadas.
- 0 pruebas fallidas.
- 0 errores detectados por Flake8.


## [2.4.0]

### Agregado
- Panel de informes individuales por alumno.
- Panel de informes generales.
- Calculo del porcentaje de asistencia.
- Resumen de presentes, ausentes y tardanzas.
- Calculo de faltas restantes.
- Advertencia preventiva al alcanzar el 80% del limite.
- Identificacion de alumnos que alcanzaron o superaron
  el limite de faltas.
- Informes restringidos segun el rol del usuario.


## [2.3.0]

### Agregado
- Registro y listado de inscripciones.
- Inscripcion de alumnos a cursos.
- Registro de asistencias por curso.
- Control automatico del limite de faltas.
- Visualizacion de faltas acumuladas.
- Seleccion de cursos segun el usuario.
- Registro del usuario responsable de la asistencia.

### Corregido
- Prevencion de inscripciones duplicadas.
- Prevencion de asistencias duplicadas por alumno,
  curso y fecha.
- Validacion de alumnos inscritos en el curso.
- Restriccion de asistencias a cursos autorizados.


## [2.2.0]

### Agregado
- Registro y listado de cursos.
- Asignacion de docentes a cursos.
- Configuracion del limite de faltas.
- Registro y listado de horarios.
- Validacion de superposicion de horarios.
- Selectores dinamicos de docentes y cursos.
- Control de permisos administrativos.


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


## [2.0.0]

### Agregado
- Sistema multiusuario.
- Inicio y cierre de sesion.
- Roles de administrador y docente.
- Autenticacion mediante usuario y contraseña.
- Almacenamiento seguro de contraseñas mediante hash.
- Proteccion CSRF.
- Control de acceso mediante roles.
- Configuracion mediante variables de entorno.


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
- Validacion de asistencia por alumno y fecha.
- Prevencion de registros contradictorios.
- Mejora de la fiabilidad e integridad de los datos.

### Calidad del software
- Mejora de la mantenibilidad.
- Mejora de la modularidad.
- Mejora de la legibilidad del codigo.
- Mayor facilidad para realizar pruebas unitarias.


## [1.0.1]

### Corregido
- Validacion del formato del DNI.
- Validacion de campos obligatorios.
- Manejo de datos invalidos.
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
