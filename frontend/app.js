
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
        const response = await fetch(`${API}/students`, {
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
