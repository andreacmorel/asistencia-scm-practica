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

const API = "/api";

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

        const result = await response.json();

        showMessage(result.message, result.success);

        if (result.success) {
            document.getElementById("studentForm").reset();
        }

    } catch (error) {
        showMessage("Error al registrar el alumno.", false);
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
        const response = await fetch(`${API}/attendance`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify(attendance)
        });

        const result = await response.json();

        showMessage(result.message, result.success);

        if (result.success) {
            document.getElementById("attendanceForm").reset();
        }

    } catch (error) {
        showMessage("Error al registrar la asistencia.", false);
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
        const response = await fetch(
            `${API}/reports/${encodeURIComponent(dni)}`
        );

        if (!response.ok) {
            throw new Error("Error de consulta");
        }

        const records = await response.json();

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
        showMessage("Error al consultar el informe.", false);
    }
}


// Eventos de los formularios
document.getElementById("studentForm")
    .addEventListener("submit", registerStudent);

document.getElementById("attendanceForm")
    .addEventListener("submit", registerAttendance);

document.getElementById("reportForm")
    .addEventListener("submit", getReport);


// Mostrar usuario actual
async function showCurrentUser() {

    const response = await secureFetch("/api/me");
    const user = await response.json();

    const role = user.role === "admin"
        ? "Administrador"
        : "Docente";

    document.getElementById("currentUser").textContent =
        `${user.username} | ${role}`;

    if (user.role !== "admin") {
        ["studentForm", "attendanceForm", "reportForm"]
            .forEach(id => {
                document.getElementById(id).closest("section")
                    .hidden = true;
            });
    }
}


// Cerrar sesion
document.getElementById("logoutButton")
    .addEventListener("click", async function () {

        const response = await secureFetch("/api/logout", {
            method: "POST"
        });

        if (response.ok) {
            window.location.href = "/login";
        }
    });


showCurrentUser();
