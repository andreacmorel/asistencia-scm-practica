
const form = document.getElementById("loginForm");
const message = document.getElementById("message");

form.addEventListener("submit", async function (event) {

    event.preventDefault();

    const data = {
        username: document.getElementById("username").value,
        password: document.getElementById("password").value
    };

    try {
        const tokenResponse = await fetch("/api/csrf");
        const token = await tokenResponse.json();

        const response = await fetch("/api/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": token.csrf_token
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (result.success) {

            window.location.href = "/";

        } else {

            message.textContent = result.message;
            message.className = "message error";
            message.hidden = false;

        }

    } catch (error) {

        message.textContent = "Error de conexión.";
        message.className = "message error";
        message.hidden = false;

    }
});
