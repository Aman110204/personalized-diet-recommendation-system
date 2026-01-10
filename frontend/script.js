// =====================================================
// 📊 GLOBAL CHART INSTANCES (PREVENT DUPLICATION)
// =====================================================
let weightChart = null;
let bmiChart = null;


// =====================================================
// 🚀 ON PAGE LOAD
// =====================================================
document.addEventListener("DOMContentLoaded", () => {

    const nameInput = document.getElementById("user_name");
    const heightInput = document.getElementById("height");
    const genderSelect = document.getElementById("gender");

    // =================================================
    // 🔐 USER ID (STABLE)
    // =================================================
    let userId = localStorage.getItem("diet_user_id");
    if (!userId) {
        userId = crypto.randomUUID();
        localStorage.setItem("diet_user_id", userId);
    }

    // =================================================
    // 👤 USER NAME
    // =================================================
    let userName = localStorage.getItem("diet_user_name");
    if (userName && userName !== "null") {
        nameInput.value = userName;
        nameInput.disabled = true;
    }

    // =================================================
    // 🔒 LOAD & LOCK HEIGHT / GENDER (VISIBLE)
    // =================================================
    if (localStorage.getItem("profile_locked")) {
        const storedHeight = localStorage.getItem("user_height");
        const storedGender = localStorage.getItem("user_gender");

        if (storedHeight) heightInput.value = storedHeight;
        if (storedGender) genderSelect.value = storedGender;

        heightInput.disabled = true;
        genderSelect.disabled = true;
        nameInput.disabled = true;
    }

    // =================================================
    // 📋 FORM HANDLING
    // =================================================
    const form = document.getElementById("dietForm");
    if (!form) {
        console.error("dietForm not found");
        return;
    }

    form.addEventListener("submit", async function (e) {
        e.preventDefault();

        // ---- ENSURE NAME ----
        if (!userName || userName === "null") {
            const enteredName = nameInput.value.trim();
            if (!enteredName) {
                alert("Please enter your name");
                return;
            }
            userName = enteredName;
            localStorage.setItem("diet_user_name", userName);
        }

        // =================================================
        // ✅ ALWAYS USE STORED HEIGHT & GENDER IF PRESENT
        // =================================================
        const storedHeight = localStorage.getItem("user_height");
        const storedGender = localStorage.getItem("user_gender");

        const data = {
            user_id: userId,
            name: userName,
            age: Number(document.getElementById("age").value),
            height_cm: storedHeight
                ? Number(storedHeight)
                : Number(heightInput.value),
            weight_kg: Number(document.getElementById("weight").value),
            gender: storedGender
                ? Number(storedGender)
                : Number(genderSelect.value),
            activity_level: Number(document.getElementById("activity").value),
            meal_preference: document.getElementById("meal_pref").value,
            diet_goal: document.getElementById("diet_goal").value,
            health_conditions: Array.from(
                document.querySelectorAll("input[name='health']:checked")
            ).map(cb => cb.value)
        };

        try {
            const response = await fetch("http://127.0.0.1:8010/predict", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(data)
            });

            if (!response.ok) {
                throw new Error("API error");
            }

            const result = await response.json();

            // =================================================
            // ✅ STORE HEIGHT & GENDER ONLY ON FIRST SUBMIT
            // =================================================
            if (!localStorage.getItem("profile_locked")) {
                localStorage.setItem("user_height", data.height_cm);
                localStorage.setItem("user_gender", data.gender);
                localStorage.setItem("profile_locked", "true");
            }

            // 🔒 LOCK INPUTS (VISUAL)
            heightInput.value = data.height_cm;
            genderSelect.value = data.gender;
            heightInput.disabled = true;
            genderSelect.disabled = true;
            nameInput.disabled = true;

            renderResult(result);
            loadDietHistory(userId);

        } catch (err) {
            console.error(err);
            alert("Failed to fetch diet plan");
        }
    });
});


// =====================================================
// 🥗 RENDER DIET RESULT
// =====================================================
function renderResult(result) {
    const output = document.getElementById("output");

    let html = `<h3>Diet Type: ${result.diet_type}</h3>`;

    for (const meal in result.meal_plan) {
        html += `<h4>${meal.toUpperCase()}</h4><ul>`;
        result.meal_plan[meal].forEach(item => {
            html += `<li>${item.replaceAll("_", " ")}</li>`;
        });
        html += `</ul>`;
    }

    output.innerHTML = html;
    loadProgress(result.user_id);
}


// =====================================================
// 📈 LOAD USER PROGRESS
// =====================================================
async function loadProgress(userId) {
    const res = await fetch(`http://127.0.0.1:8010/user/${userId}/progress`);
    const data = await res.json();
    if (data.dates) renderCharts(data);
}


// =====================================================
// 📊 RENDER CHARTS
// =====================================================
function renderCharts(data) {

    if (weightChart) weightChart.destroy();
    if (bmiChart) bmiChart.destroy();

    weightChart = new Chart(
        document.getElementById("weightChart").getContext("2d"),
        {
            type: "line",
            data: {
                labels: data.dates,
                datasets: [{ label: "Weight (kg)", data: data.weights }]
            }
        }
    );

    bmiChart = new Chart(
        document.getElementById("bmiChart").getContext("2d"),
        {
            type: "line",
            data: {
                labels: data.dates,
                datasets: [{ label: "BMI", data: data.bmis }]
            }
        }
    );
}


// =====================================================
// 📅 LOAD DIET HISTORY
// =====================================================
async function loadDietHistory(userId) {
    const res = await fetch(`http://127.0.0.1:8010/user/${userId}/diet-history`);
    const data = await res.json();

    const container = document.getElementById("dietHistory");
    if (!container) return;

    container.innerHTML = `<h3>${data.user}'s Diet History</h3>`;

    data.diets.forEach(diet => {
        let html = `<div class="diet-card">
            <strong>${diet.date}</strong> (${diet.diet_type})<br>`;

        for (const meal in diet.meal_plan) {
            html += `<b>${meal}</b>: ${diet.meal_plan[meal].join(", ")}<br>`;
        }

        html += `</div><hr>`;
        container.innerHTML += html;
    });
}


// =====================================================
// 📑 PAGE NAVIGATION
// =====================================================
function showPage(pageId) {
    document.querySelectorAll(".page").forEach(p => p.classList.remove("active"));
    document.getElementById(pageId).classList.add("active");

    const userName = localStorage.getItem("diet_user_name") || "User";
    const userId = localStorage.getItem("diet_user_id");

    if (pageId === "progress") {
        document.getElementById("progressUserInfo").innerText =
            `Progress tracking for ${userName}`;
    }

    if (pageId === "history") {
        document.getElementById("historyUserInfo").innerText =
            `Diet history for ${userName}`;
        loadDietHistory(userId);
    }
}
