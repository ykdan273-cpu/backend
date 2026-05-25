const state = {
    username: localStorage.getItem("auth_username") || "",
    password: localStorage.getItem("auth_password") || "",
    isAdmin: localStorage.getItem("auth_is_admin") === "true",
    role: localStorage.getItem("auth_role") || "",
};

const authStateEl = document.getElementById("auth-state");
const workshopsStateEl = document.getElementById("workshops-state");
const bookingsStateEl = document.getElementById("bookings-state");
const workshopsListEl = document.getElementById("workshops-list");
const bookingsListEl = document.getElementById("bookings-list");
const registerForm = document.getElementById("register-form");
const loginForm = document.getElementById("login-form");
const logoutBtn = document.getElementById("logout-btn");

function authHeader() {
    if (!state.username || !state.password) return {};
    return { Authorization: `Basic ${btoa(`${state.username}:${state.password}`)}` };
}

function setStatus(element, message, type = "") {
    element.textContent = message;
    element.className = `status ${type}`.trim();
}

function extractErrorMessage(payload, fallback) {
    if (!payload) return fallback;
    if (typeof payload === "string") return payload;
    if (payload.detail) return payload.detail;
    const firstKey = Object.keys(payload)[0];
    if (!firstKey) return fallback;
    const fieldValue = payload[firstKey];
    if (Array.isArray(fieldValue)) return `${firstKey}: ${fieldValue.join(", ")}`;
    return `${firstKey}: ${fieldValue}`;
}

async function apiRequest(url, options = {}, withAuth = false) {
    const headers = { ...(options.headers || {}) };
    if (options.body && !headers["Content-Type"]) headers["Content-Type"] = "application/json";
    if (withAuth) Object.assign(headers, authHeader());

    const response = await fetch(url, { ...options, headers });
    const text = await response.text();
    let payload = null;
    if (text) {
        try {
            payload = JSON.parse(text);
        } catch {
            payload = text;
        }
    }

    if (!response.ok) throw new Error(extractErrorMessage(payload, `HTTP ${response.status}`));
    return payload;
}

function saveAuth() {
    localStorage.setItem("auth_username", state.username);
    localStorage.setItem("auth_password", state.password);
    localStorage.setItem("auth_is_admin", state.isAdmin ? "true" : "false");
    localStorage.setItem("auth_role", state.role);
}

function clearAuth() {
    state.username = "";
    state.password = "";
    state.isAdmin = false;
    state.role = "";
    localStorage.removeItem("auth_username");
    localStorage.removeItem("auth_password");
    localStorage.removeItem("auth_is_admin");
    localStorage.removeItem("auth_role");
}

function renderAuthState() {
    if (!state.username || !state.password) {
        setStatus(authStateEl, "Вы не вошли в систему.");
        return;
    }
    const role = state.role || (state.isAdmin ? "admin" : "user");
    setStatus(authStateEl, `Вы вошли как ${state.username} (${role}).`, "success");
}

async function loadWorkshops() {
    setStatus(workshopsStateEl, "Загрузка мастер-классов...");
    workshopsListEl.innerHTML = "";

    try {
        const workshops = await apiRequest("/api/workshops/");
        setStatus(workshopsStateEl, `Загружено мастер-классов: ${workshops.length}.`, "success");

        const list = document.createElement("div");
        list.className = "list";

        workshops.forEach((workshop) => {
            const item = document.createElement("article");
            item.className = "item";
            item.innerHTML = `
                <h3>${workshop.title}</h3>
                <p><strong>Длительность:</strong> ${workshop.duration_minutes} мин</p>
                <p><strong>Лимит участников:</strong> ${workshop.participants_limit}</p>
                <p><strong>Забронировано:</strong> ${workshop.booked_count}</p>
                <p><strong>Свободно мест:</strong> ${workshop.available_slots}</p>
            `;

            if (state.username && state.password) {
                const bookBtn = document.createElement("button");
                bookBtn.textContent = workshop.available_slots > 0 ? "Записаться" : "Нет свободных мест";
                bookBtn.type = "button";
                bookBtn.disabled = workshop.available_slots <= 0;

                bookBtn.addEventListener("click", async () => {
                    bookBtn.disabled = true;
                    try {
                        await apiRequest("/api/bookings/", {
                            method: "POST",
                            body: JSON.stringify({ workshop: workshop.id }),
                        }, true);
                        setStatus(workshopsStateEl, "Бронь создана.", "success");
                        await Promise.all([loadWorkshops(), loadBookings()]);
                    } catch (error) {
                        setStatus(workshopsStateEl, error.message, "error");
                        bookBtn.disabled = false;
                    }
                });

                const actions = document.createElement("div");
                actions.className = "actions";
                actions.appendChild(bookBtn);
                item.appendChild(actions);
            }

            list.appendChild(item);
        });

        workshopsListEl.appendChild(list);
    } catch (error) {
        setStatus(workshopsStateEl, error.message, "error");
    }
}

async function loadBookings() {
    if (!state.username || !state.password) {
        bookingsListEl.innerHTML = "";
        setStatus(bookingsStateEl, "Войдите, чтобы видеть свои брони.");
        return;
    }

    setStatus(bookingsStateEl, "Загрузка броней...");
    bookingsListEl.innerHTML = "";

    try {
        const bookings = await apiRequest("/api/bookings/", {}, true);
        setStatus(bookingsStateEl, `Загружено броней: ${bookings.length}.`, "success");

        const list = document.createElement("div");
        list.className = "list";

        bookings.forEach((booking) => {
            const item = document.createElement("article");
            item.className = "item";
            item.innerHTML = `
                <h3>${booking.workshop_title}</h3>
                <p><strong>Длительность:</strong> ${booking.workshop_duration_minutes} мин</p>
            `;

            const actions = document.createElement("div");
            actions.className = "actions";
            const cancelBtn = document.createElement("button");
            cancelBtn.type = "button";
            cancelBtn.textContent = "Отменить бронь";
            cancelBtn.addEventListener("click", async () => {
                try {
                    await apiRequest(`/api/bookings/${booking.id}/`, { method: "DELETE" }, true);
                    setStatus(bookingsStateEl, "Бронь отменена.", "success");
                    await Promise.all([loadWorkshops(), loadBookings()]);
                } catch (error) {
                    setStatus(bookingsStateEl, error.message, "error");
                }
            });
            actions.appendChild(cancelBtn);
            item.appendChild(actions);
            list.appendChild(item);
        });

        bookingsListEl.appendChild(list);
    } catch (error) {
        setStatus(bookingsStateEl, error.message, "error");
    }
}

registerForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    setStatus(authStateEl, "Регистрация...");
    const payload = Object.fromEntries(new FormData(registerForm).entries());
    try {
        await apiRequest("/api/auth/register/", {
            method: "POST",
            body: JSON.stringify(payload),
        });
        setStatus(authStateEl, "Регистрация успешна. Теперь войдите.", "success");
        registerForm.reset();
    } catch (error) {
        setStatus(authStateEl, error.message, "error");
    }
});

loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    setStatus(authStateEl, "Вход...");
    const payload = Object.fromEntries(new FormData(loginForm).entries());
    try {
        const result = await apiRequest("/api/auth/login/", {
            method: "POST",
            body: JSON.stringify(payload),
        });
        state.username = payload.username;
        state.password = payload.password;
        state.isAdmin = Boolean(result.is_admin);
        state.role = result.role || (state.isAdmin ? "admin" : "user");
        saveAuth();
        renderAuthState();
        await Promise.all([loadWorkshops(), loadBookings()]);
    } catch (error) {
        setStatus(authStateEl, error.message, "error");
    }
});

logoutBtn.addEventListener("click", async () => {
    clearAuth();
    renderAuthState();
    await Promise.all([loadWorkshops(), loadBookings()]);
});

renderAuthState();
loadWorkshops();
loadBookings();
