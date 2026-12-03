
const API = "/api";


// Solicitudes seguras
async function secureFetch(url, options = {}) {

    const method = (options.method || "GET").toUpperCase();

    if (method !== "GET" && method !== "HEAD") {
        const response = await fetch("/api/csrf");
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


// Procesar respuestas del servidor
async function readResponse(response) {

    const contentType = response.headers.get("content-type") || "";

    if (!contentType.includes("application/json")) {
        throw new Error(`Error del servidor: HTTP ${response.status}`);
    }

    return await response.json();
}


// Mostrar mensajes
function showMessage(message, success = true) {

    const element = document.getElementById("message");

    element.textContent = message;
    element.hidden = false;
    element.style.background = success ? "#dcfce7" : "#fee2e2";
    element.style.color = success ? "#166534" : "#991b1b";
}


// Registrar alumno
async function registerStudent(event) {

    event.preventDefault();

    const student = {
        name: document.getElementById("name").value,
        surname: document.getElementById("surname").value,
        dni: document.getElementById("studentDni").value
    };

    try {
        const response = await secureFetch(`${API}/students`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(student)
        });

        const result = await readResponse(response);

        showMessage(result.message, result.success);

        if (result.success) {
            document.getElementById("studentForm").reset();
        }

    } catch (error) {
        console.error(error);
        showMessage("Error al registrar alumno: " + error.message, false);
    }
}


// Registrar docente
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
        const response = await secureFetch(`${API}/teachers`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(data)
        });

        const result = await readResponse(response);

        showMessage(result.message, result.success);

        if (result.success) {
            document.getElementById("teacherForm").reset();
            await loadTeachers();
        }

    } catch (error) {
        console.error("Error al registrar docente:", error);
        showMessage("Error al registrar docente: " + error.message, false);
    }
}


// Listar docentes
async function loadTeachers() {

    try {
        const response = await secureFetch(`${API}/teachers`);

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const teachers = await readResponse(response);
        const body = document.getElementById("teacherBody");

        body.replaceChildren();

        teachers.forEach(teacher => {

            const row = document.createElement("tr");

            const values = [
                teacher.name,
                teacher.surname,
                teacher.dni,
                teacher.username
            ];

            values.forEach(value => {
                const cell = document.createElement("td");

                cell.textContent = value;
                row.appendChild(cell);
            });

            body.appendChild(row);
        });

    } catch (error) {
        console.error(error);
        showMessage("Error al consultar docentes: " + error.message, false);
    }
}


// Registrar asistencia
async function registerAttendance(event) {

    event.preventDefault();

    const attendance = {
        dni: document.getElementById("attendanceDni").value,
        status: document.getElementById("status").value
    };

    try {
        const response = await secureFetch(`${API}/attendance`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(attendance)
        });

        const result = await readResponse(response);

        showMessage(result.message, result.success);

        if (result.success) {
            document.getElementById("attendanceForm").reset();
        }

    } catch (error) {
        console.error(error);
        showMessage("Error al registrar asistencia: " + error.message, false);
    }
}


// Consultar informe individual
async function getReport(event) {

    event.preventDefault();

    const dni = document.getElementById("reportDni").value;
    const table = document.getElementById("reportTable");
    const tbody = table.querySelector("tbody");

    tbody.replaceChildren();
    table.hidden = true;

    try {
        const response = await secureFetch(
            `${API}/reports/${encodeURIComponent(dni)}`
        );

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const records = await readResponse(response);

        if (records.length === 0) {
            showMessage("No se encontraron registros.", false);
            return;
        }

        records.forEach(record => {

            const row = document.createElement("tr");

            const values = [
                `${record.name} ${record.surname}`,
                record.dni,
                record.date,
                record.time,
                record.status
            ];

            values.forEach((value, index) => {

                const cell = document.createElement("td");

                cell.textContent = value;

                if (index === 4) {
                    cell.className = record.status.toLowerCase();
                }

                row.appendChild(cell);
            });

            tbody.appendChild(row);
        });

        table.hidden = false;

        showMessage("Informe generado correctamente.");

    } catch (error) {
        console.error(error);
        showMessage("Error al consultar informe: " + error.message, false);
    }
}


// Mostrar usuario actual
async function showCurrentUser() {

    try {
        const response = await secureFetch(`${API}/me`);

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const user = await readResponse(response);

        const role = user.role === "admin"
            ? "Administrador"
            : "Docente";

        document.getElementById("currentUser").textContent =
            `${user.username} | ${role}`;

        if (user.role !== "admin") {

            [
                "studentForm",
                "teacherForm",
                "attendanceForm",
                "reportForm"
            ].forEach(id => {
                document.getElementById(id)
                    .closest("section").hidden = true;
            });

        } else {
            await loadTeachers();
        }

    } catch (error) {
        console.error(error);
        showMessage("Error al consultar usuario: " + error.message, false);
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
        showMessage("Error al cerrar sesion: " + error.message, false);
    }
}


// Eventos de los formularios
document.getElementById("studentForm")
    .addEventListener("submit", registerStudent);

document.getElementById("teacherForm")
    .addEventListener("submit", registerTeacher);

document.getElementById("attendanceForm")
    .addEventListener("submit", registerAttendance);

document.getElementById("reportForm")
    .addEventListener("submit", getReport);

document.getElementById("logoutButton")
    .addEventListener("click", logout);


// Inicializar sistema
showCurrentUser();
