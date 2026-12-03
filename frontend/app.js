const API = "/api";

// ==========================================
// CONFIGURACION Y FUNCIONES GENERALES
// ==========================================

async function secureFetch(url, options = {}) {

    const method = (options.method || "GET").toUpperCase();

    if (method !== "GET" && method !== "HEAD") {

        const response = await fetch("/api/csrf");

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const token = await response.json();

        options.headers = {
            ...options.headers,
            "X-CSRFToken": token.csrf_token
        };
    }

    const response = await fetch(url, options);

    if (response.status === 401) {
        window.location.href = "/login";
        throw new Error("Sesion finalizada");
    }

    return response;
}


async function readResponse(response) {

    const contentType =
        response.headers.get("content-type") || "";

    if (!contentType.includes("application/json")) {

        throw new Error(
            `Error del servidor: HTTP ${response.status}`
        );
    }

    return await response.json();
}


function showMessage(message, success = true) {

    const element = document.getElementById("message");

    element.textContent = message;
    element.hidden = false;

    element.style.background =
        success ? "#dcfce7" : "#fee2e2";

    element.style.color =
        success ? "#166534" : "#991b1b";
}


async function getData(endpoint) {

    const response = await secureFetch(`${API}${endpoint}`);

    if (!response.ok) {
        throw new Error(`HTTP ${response.status}`);
    }

    return await readResponse(response);
}


async function postData(endpoint, data) {

    const response = await secureFetch(`${API}${endpoint}`, {

        method: "POST",

        headers: {
            "Content-Type": "application/json"
        },

        body: JSON.stringify(data)
    });

    return await readResponse(response);
}


function appendTableRow(body, values) {

    const row = document.createElement("tr");

    values.forEach(value => {

        const cell = document.createElement("td");

        cell.textContent = value;

        row.appendChild(cell);
    });

    body.appendChild(row);
}


function fillSelect(id, records, placeholder, getLabel) {

    const select = document.getElementById(id);

    select.replaceChildren();

    const defaultOption = document.createElement("option");

    defaultOption.value = "";
    defaultOption.textContent = placeholder;

    select.appendChild(defaultOption);

    records.forEach(record => {

        const option = document.createElement("option");

        option.value = record.id;
        option.textContent = getLabel(record);

        select.appendChild(option);
    });
}


// ==========================================
// MODULO DE ALUMNOS
// ==========================================

async function registerStudent(event) {

    event.preventDefault();

    const student = {

        name: document.getElementById("name").value,

        surname: document.getElementById("surname").value,

        dni: document.getElementById("studentDni").value
    };

    try {

        const result = await postData("/students", student);

        showMessage(result.message, result.success);

        if (result.success) {

            document.getElementById("studentForm").reset();

            await loadStudentOptions();
        }

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al registrar alumno: " + error.message,
            false
        );
    }
}


async function loadStudentOptions() {

    try {

        const students = await getData("/students");

        fillSelect(
            "enrollmentStudent",
            students,
            "Seleccione un alumno",
            student =>
                `${student.name} ${student.surname} - ${student.dni}`
        );

        updateEnrollmentButton();

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al cargar alumnos: " + error.message,
            false
        );
    }
}


// ==========================================
// MODULO DE DOCENTES
// ==========================================

async function registerTeacher(event) {

    event.preventDefault();

    const data = {

        name: document.getElementById("teacherName").value,

        surname: document.getElementById("teacherSurname").value,

        dni: document.getElementById("teacherDni").value,

        username: document.getElementById("teacherUsername").value,

        password: document.getElementById("teacherPassword").value
    };

    try {

        const result = await postData("/teachers", data);

        showMessage(result.message, result.success);

        if (result.success) {

            document.getElementById("teacherForm").reset();

            await loadTeachers();
            await loadTeacherOptions();
        }

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al registrar docente: " + error.message,
            false
        );
    }
}


async function loadTeachers() {

    try {

        const teachers = await getData("/teachers");

        const body = document.getElementById("teacherBody");

        body.replaceChildren();

        teachers.forEach(teacher => {

            appendTableRow(body, [
                teacher.name,
                teacher.surname,
                teacher.dni,
                teacher.username
            ]);
        });

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al consultar docentes: " + error.message,
            false
        );
    }
}


async function loadTeacherOptions() {

    try {

        const teachers = await getData("/teachers");

        fillSelect(
            "courseTeacher",
            teachers,
            "Seleccione un docente",
            teacher => `${teacher.name} ${teacher.surname}`
        );

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al cargar docentes: " + error.message,
            false
        );
    }
}


// ==========================================
// MODULO DE CURSOS
// ==========================================

async function registerCourse(event) {

    event.preventDefault();

    const data = {

        name: document.getElementById("courseName").value,

        division: document.getElementById("courseDivision").value,

        teacher_id: Number(
            document.getElementById("courseTeacher").value
        ),

        absence_limit: Number(
            document.getElementById("absenceLimit").value
        )
    };

    try {

        const result = await postData("/courses", data);

        showMessage(result.message, result.success);

        if (result.success) {

            document.getElementById("courseForm").reset();

            await loadCourses();
            await loadCourseOptions();
            await loadEnrollmentCourses();
            await loadAttendanceCourses();
        }

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al registrar curso: " + error.message,
            false
        );
    }
}


async function loadCourses() {

    try {

        const courses = await getData("/courses");

        const body = document.getElementById("courseBody");

        body.replaceChildren();

        courses.forEach(course => {

            appendTableRow(body, [

                course.name,

                course.division,

                `${course.teacher_name} ${course.teacher_surname}`,

                course.absence_limit,

                course.active === 1 ? "Activo" : "Inactivo"
            ]);
        });

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al consultar cursos: " + error.message,
            false
        );
    }
}


// ==========================================
// MODULO DE HORARIOS
// ==========================================

async function loadCourseOptions() {

    const button = document.querySelector(
        "#scheduleForm button[type='submit']"
    );

    button.disabled = true;

    try {

        const courses = await getData("/courses");

        const activeCourses = courses.filter(
            course => course.active === 1
        );

        fillSelect(
            "scheduleCourse",
            activeCourses,
            "Seleccione un curso",
            course => `${course.name} - ${course.division}`
        );

        button.disabled = activeCourses.length === 0;

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al cargar cursos: " + error.message,
            false
        );
    }
}


async function registerSchedule(event) {

    event.preventDefault();

    const data = {

        course_id: Number(
            document.getElementById("scheduleCourse").value
        ),

        day: document.getElementById("scheduleDay").value,

        start_time: document.getElementById("startTime").value,

        end_time: document.getElementById("endTime").value
    };

    try {

        const result = await postData("/schedules", data);

        showMessage(result.message, result.success);

        if (result.success) {

            document.getElementById("scheduleForm").reset();

            await loadSchedules();
        }

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al registrar horario: " + error.message,
            false
        );
    }
}


async function loadSchedules() {

    try {

        const schedules = await getData("/schedules");

        const body = document.getElementById("scheduleBody");

        body.replaceChildren();

        schedules.forEach(schedule => {

            appendTableRow(body, [

                schedule.course_name,

                schedule.division,

                `${schedule.teacher_name} ${schedule.teacher_surname}`,

                schedule.day,

                schedule.start_time,

                schedule.end_time
            ]);
        });

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al consultar horarios: " + error.message,
            false
        );
    }
}


// ==========================================
// MODULO DE INSCRIPCIONES
// ==========================================

async function loadEnrollmentCourses() {

    try {

        const courses = await getData("/courses");

        const activeCourses = courses.filter(
            course => course.active === 1
        );

        fillSelect(
            "enrollmentCourse",
            activeCourses,
            "Seleccione un curso",
            course => `${course.name} - ${course.division}`
        );

        updateEnrollmentButton();

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al cargar cursos: " + error.message,
            false
        );
    }
}


function updateEnrollmentButton() {

    const student =
        document.getElementById("enrollmentStudent");

    const course =
        document.getElementById("enrollmentCourse");

    const button = document.querySelector(
        "#enrollmentForm button[type='submit']"
    );

    button.disabled = !student.value || !course.value;
}


async function registerEnrollment(event) {

    event.preventDefault();

    const data = {

        student_id: Number(
            document.getElementById("enrollmentStudent").value
        ),

        course_id: Number(
            document.getElementById("enrollmentCourse").value
        )
    };

    try {

        const result = await postData("/enrollments", data);

        showMessage(result.message, result.success);

        if (result.success) {

            document.getElementById("enrollmentForm").reset();

            updateEnrollmentButton();

            await loadEnrollments();
        }

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al inscribir alumno: " + error.message,
            false
        );
    }
}


async function loadEnrollments() {

    try {

        const enrollments = await getData("/enrollments");

        const body = document.getElementById("enrollmentBody");

        body.replaceChildren();

        enrollments.forEach(enrollment => {

            appendTableRow(body, [

                `${enrollment.student_name} ${enrollment.student_surname}`,

                enrollment.dni,

                enrollment.course_name,

                enrollment.division,

                enrollment.enrollment_date
            ]);
        });

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al consultar inscripciones: " + error.message,
            false
        );
    }
}


// ==========================================
// MODULO DE ASISTENCIAS
// ==========================================

async function loadAttendanceCourses() {

    const button = document.querySelector(
        "#attendanceForm button[type='submit']"
    );

    button.disabled = true;

    fillSelect(
        "attendanceCourse",
        [],
        "Seleccione un curso",
        course => course.name
    );

    try {

        const courses = await getData("/available-courses");

        fillSelect(
            "attendanceCourse",
            courses,
            "Seleccione un curso",
            course => `${course.name} - ${course.division}`
        );

        button.disabled = courses.length === 0;

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al cargar cursos disponibles: " + error.message,
            false
        );
    }
}


async function registerAttendance(event) {

    event.preventDefault();

    document.getElementById("absenceResult").hidden = true;

    const attendance = {

        dni: document.getElementById("attendanceDni").value,

        course_id: Number(
            document.getElementById("attendanceCourse").value
        ),

        status: document.getElementById("status").value
    };

    try {

        const result = await postData(
            "/attendance",
            attendance
        );

        showMessage(result.message, result.success);

        if (result.success) {

            showAbsenceResult(result);

            document.getElementById("attendanceDni").value = "";

            document.getElementById("status").value = "Presente";
        }

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al registrar asistencia: " + error.message,
            false
        );
    }
}


// ==========================================
// CONTROL DEL LIMITE DE FALTAS
// ==========================================

function showAbsenceResult(result) {

    const container =
        document.getElementById("absenceResult");

    const count =
        document.getElementById("absenceCount");

    const status =
        document.getElementById("absenceStatus");

    count.textContent =
        `Faltas acumuladas: ${result.absences} de ${result.absence_limit}`;

    if (result.limit_exceeded) {

        status.textContent =
            "El alumno superó el límite de faltas.";

        status.style.color = "#991b1b";

        container.style.background = "#fee2e2";

    } else if (result.limit_reached) {

        status.textContent =
            "El alumno alcanzó el límite de faltas.";

        status.style.color = "#92400e";

        container.style.background = "#fef3c7";

    } else {

        status.textContent =
            "El alumno se encuentra dentro del límite.";

        status.style.color = "#166534";

        container.style.background = "#dcfce7";
    }

    container.style.padding = "15px";

    container.style.borderRadius = "8px";

    container.style.marginTop = "15px";

    container.hidden = false;
}


// ==========================================
// MODULO DE INFORMES
// ==========================================

function renderSummary(id, summary, extra = {}) {

    const container = document.getElementById(id);

    container.replaceChildren();

    container.className = "report-summary";

    const values = {

        ...extra,

        "Presentes": summary.present,

        "Tardanzas": summary.late,

        "Ausentes": summary.absent,

        "Total de registros": summary.total,

        "Asistencia": summary.total
            ? `${summary.percentage}%`
            : "Sin registros"
    };

    Object.entries(values).forEach(([label, value]) => {

        const card = document.createElement("div");

        card.className = "summary-card";

        const title = document.createElement("span");

        title.textContent = label;

        const number = document.createElement("strong");

        number.textContent = value;

        card.appendChild(title);

        card.appendChild(number);

        container.appendChild(card);
    });

    container.hidden = false;
}


// Informe individual

async function getReport(event) {

    event.preventDefault();

    const dni = document.getElementById("reportDni").value.trim();

    const table = document.getElementById("reportTable");

    const body = document.getElementById("reportBody");

    body.replaceChildren();

    table.hidden = true;

    document.getElementById("individualSummary").hidden = true;

    if (!/^\d{7,8}$/.test(dni)) {

        showMessage("Ingrese un DNI válido.", false);

        return;
    }

    try {

        const response = await secureFetch(
            `${API}/reports/${encodeURIComponent(dni)}`
        );

        const result = await readResponse(response);

        if (!response.ok || !result.success) {

            showMessage(
                result.message || "No se pudo generar el informe.",
                false
            );

            return;
        }

        renderSummary(
            "individualSummary",
            result.summary,
            {
                "Alumno":
                    `${result.student.name} ${result.student.surname}`,

                "DNI": result.student.dni
            }
        );

        result.courses.forEach(course => {

            appendTableRow(body, [

                course.course_name,

                course.division,

                course.present,

                course.late,

                course.absent,

                course.total
                    ? `${course.percentage}%`
                    : "Sin registros",

                course.absence_limit,

                course.remaining_absences,

                course.absence_status
            ]);
        });

        table.hidden = false;

        showMessage("Informe generado correctamente.");

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al consultar informe: " + error.message,
            false
        );
    }
}


// Informe general

async function getGeneralReport() {

    const table = document.getElementById("generalReportTable");

    const body = document.getElementById("generalReportBody");

    body.replaceChildren();

    table.hidden = true;

    document.getElementById("generalSummary").hidden = true;

    try {

        const result = await getData("/reports/general");

        if (!result.success) {

            showMessage(result.message, false);

            return;
        }

        renderSummary(
            "generalSummary",
            result.summary,
            {

                "Alumnos inscritos": result.summary.students,

                "Cursos con inscritos": result.summary.courses,

                "Inscripciones en riesgo": result.summary.at_risk,

                "Límite alcanzado": result.summary.limit_reached,

                "Límite superado": result.summary.limit_exceeded
            }
        );

        result.records.forEach(record => {

            appendTableRow(body, [

                `${record.name} ${record.surname}`,

                record.dni,

                record.course_name,

                record.division,

                record.present,

                record.late,

                record.absent,

                record.total
                    ? `${record.percentage}%`
                    : "Sin registros",

                record.absence_limit,

                record.absence_status
            ]);
        });

        table.hidden = false;

        showMessage("Informe general generado correctamente.");

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al generar informe general: " + error.message,
            false
        );
    }
}


// ==========================================
// SESION Y PERMISOS DE USUARIO
// ==========================================

async function showCurrentUser() {

    const adminSections = [

        "studentSection",

        "teacherSection",

        "courseSection",

        "scheduleSection",

        "enrollmentSection"
    ];

    // Ocultar modulos hasta comprobar los permisos

    adminSections.forEach(id => {

        document.getElementById(id).hidden = true;
    });

    document.getElementById("attendanceSection").hidden = true;

    document.getElementById("reportSection").hidden = true;

    document.getElementById("generalReportSection").hidden = true;

    try {

        const user = await getData("/me");

        const isAdmin = user.role === "admin";

        const isTeacher = user.role === "teacher";

        const role = isAdmin ? "Administrador" : "Docente";

        document.getElementById("currentUser").textContent =
            `${user.username} | ${role}`;

        // Modulos exclusivos del administrador

        adminSections.forEach(id => {

            document.getElementById(id).hidden = !isAdmin;
        });

        // Asistencias e informes para ambos usuarios

        document.getElementById("attendanceSection").hidden =
            !(isAdmin || isTeacher);

        document.getElementById("reportSection").hidden =
            !(isAdmin || isTeacher);

        document.getElementById("generalReportSection").hidden =
            !(isAdmin || isTeacher);

        // Cargar modulos administrativos

        if (isAdmin) {

            await loadTeachers();

            await loadTeacherOptions();

            await loadCourses();

            await loadCourseOptions();

            await loadSchedules();

            await loadStudentOptions();

            await loadEnrollmentCourses();

            await loadEnrollments();
        }

        // Cargar cursos segun los permisos

        if (isAdmin || isTeacher) {

            await loadAttendanceCourses();
        }

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al consultar usuario: " + error.message,
            false
        );
    }
}


// Cerrar sesion

async function logout() {

    try {

        const response = await secureFetch(`${API}/logout`, {

            method: "POST"
        });

        if (response.ok) {

            window.location.href = "/login";

        } else {

            throw new Error(`HTTP ${response.status}`);
        }

    } catch (error) {

        console.error(error);

        showMessage(
            "Error al cerrar sesion: " + error.message,
            false
        );
    }
}


// ==========================================
// EVENTOS DE LOS FORMULARIOS
// ==========================================

document.getElementById("studentForm")
    .addEventListener("submit", registerStudent);

document.getElementById("teacherForm")
    .addEventListener("submit", registerTeacher);

document.getElementById("courseForm")
    .addEventListener("submit", registerCourse);

document.getElementById("scheduleForm")
    .addEventListener("submit", registerSchedule);

document.getElementById("enrollmentForm")
    .addEventListener("submit", registerEnrollment);

document.getElementById("enrollmentStudent")
    .addEventListener("change", updateEnrollmentButton);

document.getElementById("enrollmentCourse")
    .addEventListener("change", updateEnrollmentButton);

document.getElementById("attendanceForm")
    .addEventListener("submit", registerAttendance);

document.getElementById("reportForm")
    .addEventListener("submit", getReport);

document.getElementById("generalReportButton")
    .addEventListener("click", getGeneralReport);

document.getElementById("logoutButton")
    .addEventListener("click", logout);


// ==========================================
// INICIALIZACION DEL SISTEMA
// ==========================================

showCurrentUser();