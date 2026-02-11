const API_BASE_URL =
    window.DIET_API_BASE_URL ||
    (window.location.protocol.startsWith("http")
        ? window.location.origin
        : "http://127.0.0.1:8010");

let weightChart = null;
let bmiChart = null;

function getToken() {
    return localStorage.getItem("diet_access_token") || "";
}

function getRole() {
    return localStorage.getItem("diet_role") || "";
}

function getUserId() {
    return localStorage.getItem("diet_user_id") || "";
}

function authHeaders() {
    const token = getToken();
    return token
        ? { "Content-Type": "application/json", Authorization: `Bearer ${token}` }
        : { "Content-Type": "application/json" };
}

function parseCommaInput(value) {
    return value
        .split(",")
        .map((x) => x.trim())
        .filter(Boolean);
}

function showPage(pageId) {
    document.querySelectorAll(".page").forEach((p) => p.classList.remove("active"));
    document.getElementById(pageId).classList.add("active");
}

function updateRoleUI() {
    const role = getRole();
    document.getElementById("sessionLabel").innerText = role ? `Logged in: ${role}` : "Guest";
    document.querySelectorAll(".user-only").forEach((el) => {
        el.classList.toggle("hidden", role !== "user");
    });
    document.querySelectorAll(".staff-only").forEach((el) => {
        el.classList.toggle("hidden", !(role === "doctor" || role === "admin"));
    });
    document.querySelectorAll(".admin-only").forEach((el) => {
        el.classList.toggle("hidden", role !== "admin");
    });

    if (role === "doctor") {
        showPage("doctorPanel");
    } else if (role === "admin") {
        showPage("adminPanel");
    } else {
        showPage("dashboard");
    }
}

function enterApp() {
    document.getElementById("authPage").classList.add("hidden");
    document.getElementById("appShell").classList.remove("hidden");
    document.getElementById("logoutBtn").classList.remove("hidden");
    updateRoleUI();
}

function leaveApp() {
    document.getElementById("authPage").classList.remove("hidden");
    document.getElementById("appShell").classList.add("hidden");
    document.getElementById("logoutBtn").classList.add("hidden");
}

function logout() {
    localStorage.removeItem("diet_access_token");
    localStorage.removeItem("diet_role");
    localStorage.removeItem("diet_user_id");
    leaveApp();
}

async function fetchJson(url, options = {}) {
    const res = await fetch(url, options);
    const body = await res.json().catch(() => ({}));
    if (!res.ok) {
        throw new Error(body.detail || "Request failed");
    }
    return body;
}

async function handleLogin(e) {
    e.preventDefault();
    const payload = {
        email: document.getElementById("loginEmail").value.trim(),
        password: document.getElementById("loginPassword").value,
    };
    const data = await fetchJson(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });
    localStorage.setItem("diet_access_token", data.access_token);
    localStorage.setItem("diet_role", data.role);
    if (data.user_id) {
        localStorage.setItem("diet_user_id", data.user_id);
    }
    enterApp();
}

async function handleRegister(e) {
    e.preventDefault();
    const payload = {
        name: document.getElementById("registerName").value.trim(),
        email: document.getElementById("registerEmail").value.trim(),
        password: document.getElementById("registerPassword").value,
        role: document.getElementById("registerRole").value,
        signup_key: document.getElementById("registerSignupKey").value || null,
    };
    await fetchJson(`${API_BASE_URL}/auth/register`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });
    alert("Registered. Please login.");
    e.target.reset();
}

async function handleDietSubmit(e) {
    e.preventDefault();
    const userId = getUserId();
    if (!userId && getRole() === "user") {
        alert("Please login again to link your user account.");
        return;
    }
    const payload = {
        user_id: userId || null,
        name: document.getElementById("user_name").value.trim(),
        age: Number(document.getElementById("age").value),
        height_cm: Number(document.getElementById("height").value),
        weight_kg: Number(document.getElementById("weight").value),
        gender: Number(document.getElementById("gender").value),
        activity_level: Number(document.getElementById("activity").value),
        meal_preference: document.getElementById("meal_pref").value,
        diet_goal: document.getElementById("diet_goal").value,
        health_conditions: Array.from(
            document.querySelectorAll("input[name='health']:checked")
        ).map((cb) => cb.value),
        preferred_foods: parseCommaInput(document.getElementById("preferredFoods").value),
        disliked_foods: parseCommaInput(document.getElementById("dislikedFoods").value),
    };

    const data = await fetchJson(`${API_BASE_URL}/predict`, {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify(payload),
    });

    localStorage.setItem("diet_user_id", data.user_id);
    renderDiet(data);
    await loadDietHistory();
    await loadProgress();
}

function renderDiet(result) {
    const output = document.getElementById("output");
    let html = `<h3>Diet Plan: ${result.diet_type}</h3>`;
    Object.keys(result.meal_plan).forEach((meal) => {
        html += `<h4>${meal.toUpperCase()}</h4><ul>`;
        result.meal_plan[meal].forEach((item) => {
            html += `<li>${item.replaceAll("_", " ")}</li>`;
        });
        html += "</ul>";
    });
    output.innerHTML = html;
}

async function loadProgress() {
    const userId = getUserId();
    if (!userId) return;
    const data = await fetchJson(`${API_BASE_URL}/user/${userId}/progress`, {
        headers: authHeaders(),
    });
    if (!data.dates) return;

    if (weightChart) weightChart.destroy();
    if (bmiChart) bmiChart.destroy();
    document.getElementById("progressUserInfo").innerText = `Progress for ${userId}`;

    weightChart = new Chart(document.getElementById("weightChart").getContext("2d"), {
        type: "line",
        data: { labels: data.dates, datasets: [{ label: "Weight (kg)", data: data.weights }] },
    });
    bmiChart = new Chart(document.getElementById("bmiChart").getContext("2d"), {
        type: "line",
        data: { labels: data.dates, datasets: [{ label: "BMI", data: data.bmis }] },
    });
}

async function loadDietHistory() {
    const userId = getUserId();
    if (!userId) return;
    const data = await fetchJson(`${API_BASE_URL}/user/${userId}/diet-history`, {
        headers: authHeaders(),
    });
    const container = document.getElementById("dietHistory");
    if (!data.diets || data.diets.length === 0) {
        container.innerHTML = "<p>No previous diets available.</p>";
        return;
    }
    container.innerHTML = "";
    data.diets.forEach((diet) => {
        let block = `<div class="diet-card"><div class="label">${diet.date} | ${diet.status}</div>`;
        block += `<strong>${diet.diet_type}</strong>`;
        if (diet.change_reason) {
            block += `<div class="label">Reason: ${diet.change_reason}</div>`;
        }
        if (diet.auto_generated) {
            block += `<div class="label">Auto-updated by scheduler</div>`;
        }
        Object.keys(diet.meal_plan).forEach((meal) => {
            block += `<div><b>${meal}</b>: ${diet.meal_plan[meal].join(", ")}</div>`;
        });
        block += "</div>";
        container.innerHTML += block;
    });
}

async function savePreferences(e) {
    e.preventDefault();
    const userId = getUserId();
    if (!userId) return;
    const payload = {
        meal_preference: document.getElementById("prefMealPreference").value || null,
        preferred_foods: parseCommaInput(document.getElementById("prefFoods").value),
        disliked_foods: parseCommaInput(document.getElementById("disFoods").value),
        health_conditions: Array.from(
            document.querySelectorAll("input[name='pref_health']:checked")
        ).map((cb) => cb.value),
    };
    await fetchJson(`${API_BASE_URL}/user/${userId}/preferences`, {
        method: "PUT",
        headers: authHeaders(),
        body: JSON.stringify(payload),
    });
    alert("Preferences saved.");
}

async function requestDietChange(e) {
    e.preventDefault();
    const userId = getUserId();
    if (!userId) return;
    const payload = {
        requested_goal: document.getElementById("requestedGoal").value,
        reason: document.getElementById("changeReason").value.trim(),
    };
    const data = await fetchJson(`${API_BASE_URL}/user/${userId}/change-diet`, {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify(payload),
    });
    document.getElementById("changeDietStatus").innerHTML =
        `<p class="status-ok">Submitted request #${data.request_id}</p>`;
}

async function loadChangeRequests() {
    const data = await fetchJson(`${API_BASE_URL}/doctor/change-requests`, {
        headers: authHeaders(),
    });
    const container = document.getElementById("doctorRequests");
    if (!data.length) {
        container.innerHTML = "<p>No requests available.</p>";
        return;
    }
    container.innerHTML = "";
    data.forEach((row) => {
        container.innerHTML += `
            <div class="request-card">
                <div><strong>${row.user_name}</strong> (${row.user_id})</div>
                <div><b>Requested:</b> ${row.requested_goal}</div>
                <div><b>Reason:</b> ${row.reason}</div>
                <div><b>Status:</b> ${row.status}</div>
                <textarea id="note-${row.id}" rows="2" placeholder="Review note"></textarea>
                <div class="grid">
                    <button onclick="reviewRequest(${row.id}, true)">Approve</button>
                    <button onclick="reviewRequest(${row.id}, false)">Reject</button>
                </div>
            </div>`;
    });
}

async function reviewRequest(id, approve) {
    const note = document.getElementById(`note-${id}`).value.trim() || "Reviewed by staff";
    await fetchJson(`${API_BASE_URL}/doctor/change-requests/${id}/review`, {
        method: "POST",
        headers: authHeaders(),
        body: JSON.stringify({ approve, review_note: note }),
    });
    await loadChangeRequests();
}

async function loadAdminOverview() {
    const data = await fetchJson(`${API_BASE_URL}/admin/overview`, { headers: authHeaders() });
    document.getElementById("adminOverview").innerHTML = `
        <p><b>Total Users:</b> ${data.total_users}</p>
        <p><b>Active Diets:</b> ${data.active_diets}</p>
        <p><b>Pending Requests:</b> ${data.pending_change_requests}</p>
        <p><b>Doctors:</b> ${data.doctors}</p>`;
}

async function loadAdminUsers() {
    const users = await fetchJson(`${API_BASE_URL}/admin/users`, { headers: authHeaders() });
    const container = document.getElementById("adminUsers");
    if (!users.length) {
        container.innerHTML = "<p>No users found.</p>";
        return;
    }
    container.innerHTML = users
        .map(
            (u) => `
            <div class="diet-card">
                <div><strong>${u.name}</strong> (${u.user_id})</div>
                <div>Goal: ${u.current_diet_goal}</div>
                <div>Preference: ${u.meal_preference}</div>
                <div>Health: ${(u.health_conditions || []).join(", ") || "none"}</div>
            </div>`
        )
        .join("");
}

async function runAutoRefresh() {
    await fetchJson(`${API_BASE_URL}/admin/run-auto-refresh`, {
        method: "POST",
        headers: authHeaders(),
    });
    alert("Auto refresh job executed.");
    await loadAdminOverview();
}

document.addEventListener("DOMContentLoaded", () => {
    document.getElementById("logoutBtn").classList.toggle("hidden", !getToken());
    document.getElementById("loginForm").addEventListener("submit", async (e) => {
        try {
            await handleLogin(e);
            document.getElementById("logoutBtn").classList.remove("hidden");
        } catch (err) {
            alert(err.message);
        }
    });
    document.getElementById("registerForm").addEventListener("submit", async (e) => {
        try {
            await handleRegister(e);
        } catch (err) {
            alert(err.message);
        }
    });
    document.getElementById("dietForm").addEventListener("submit", async (e) => {
        try {
            await handleDietSubmit(e);
        } catch (err) {
            alert(err.message);
        }
    });
    document.getElementById("preferencesForm").addEventListener("submit", async (e) => {
        try {
            await savePreferences(e);
        } catch (err) {
            alert(err.message);
        }
    });
    document.getElementById("changeDietForm").addEventListener("submit", async (e) => {
        try {
            await requestDietChange(e);
        } catch (err) {
            alert(err.message);
        }
    });

    document.querySelectorAll(".nav-btn").forEach((btn) => {
        btn.addEventListener("click", async () => {
            showPage(btn.dataset.page);
            if (btn.dataset.page === "progress") await loadProgress();
            if (btn.dataset.page === "history") await loadDietHistory();
            if (btn.dataset.page === "doctorPanel") await loadChangeRequests();
            if (btn.dataset.page === "adminPanel") {
                await loadAdminOverview();
                await loadAdminUsers();
            }
        });
    });

    if (getToken()) {
        enterApp();
    } else {
        leaveApp();
    }
});
