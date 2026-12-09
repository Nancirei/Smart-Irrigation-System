
let soilChart;

const $ = (id) => document.getElementById(id);

function initializeChart() {
    const ctx = $("soilChart").getContext("2d");

    soilChart = new Chart(ctx, {
        type: "line",
        data: {
            labels: [],
            datasets: [{
                label: "Kelembapan Tanah (%)",
                data: [],
                borderColor: "#16834a",
                backgroundColor: "rgba(22,131,74,0.1)",
                borderWidth: 3,
                fill: true,
                tension: 0.4
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: false,
            scales: {
                y: {
                    min: 0,
                    max: 100
                }
            }
        }
    });
}

function updateDashboard(data) {
    $("soilValue").textContent = data.soil_moisture.toFixed(1) + "%";
    $("temperatureValue").textContent = data.temperature.toFixed(1) + "°C";
    $("humidityValue").textContent = data.air_humidity.toFixed(1) + "%";
    $("waterUsage").textContent = data.water_usage.toFixed(2) + " L";

    $("soilBar").style.width = data.soil_moisture + "%";
    $("deviceTemperature").textContent = data.temperature.toFixed(1) + "°C";

    $("pumpVisual").textContent = data.pump ? "ON" : "OFF";
    $("pumpVisual").classList.toggle("active", data.pump);

    $("pumpDescription").textContent =
        data.pump ? "Pompa sedang bekerja" : "Pompa tidak aktif";

    $("servoValue").textContent = data.servo + "°";

    $("ledVisual").textContent = data.led ? "● ON" : "● OFF";
    $("ledVisual").classList.toggle("active", data.led);

    $("lcdDisplay").textContent = data.lcd;
    $("plantCondition").textContent = data.plant_condition;

    $("plantVisual").textContent =
        data.plant_condition === "NEEDS WATER" ? "🥀" :
        data.plant_condition === "HEALTHY" ? "🌳" : "🌿";

    $("aiDecision").textContent = data.ai.decision;
    $("aiReason").textContent = data.ai.reason;
    $("aiConfidence").textContent = data.ai.confidence + "%";

    $("modeSelect").value = data.mode;

    $("btnOn").disabled = data.mode !== "MANUAL";
    $("btnOff").disabled = data.mode !== "MANUAL";

    $("controlMessage").textContent =
        data.mode === "AUTO"
        ? "Automatic Mode: AI mengendalikan pompa."
        : "Manual Mode: gunakan tombol POWER ON/OFF.";

    soilChart.data.labels = data.history.map(item => item.time);
    soilChart.data.datasets[0].data =
        data.history.map(item => item.soil_moisture);
    soilChart.update();

    updateActivityLog(data.activity_log);
}

function updateActivityLog(logs) {
    const container = $("activityLog");

    if (!logs || logs.length === 0) {
        container.textContent = "Belum ada aktivitas.";
        return;
    }

    container.innerHTML = logs.map(item => `
        <div class="activity-item">
            <span class="activity-time">${item.time}</span>
            <span>${item.message}</span>
        </div>
    `).join("");
}

async function fetchDashboard() {
    try {
        const response = await fetch("/api/state", {
            cache: "no-store"
        });

        if (!response.ok) {
            throw new Error("API tidak dapat diakses: " + response.status);
        }

        const data = await response.json();

        updateDashboard(data);

        $("connectionStatus").textContent = "System Connected";
        $("connectionStatus").previousElementSibling.style.background = "#16b957";

    } catch (error) {
        console.error(error);

        $("connectionStatus").textContent = "Connection Error";
        $("connectionStatus").previousElementSibling.style.background = "#dc5555";
    }
}

async function changeMode(mode) {
    try {
        const response = await fetch("/api/mode", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({mode})
        });

        const result = await response.json();

        if (!response.ok) throw new Error(result.message);

        await fetchDashboard();

    } catch (error) {
        alert(error.message);
    }
}

async function controlPump(status) {
    try {
        const response = await fetch("/api/pump", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({status})
        });

        const result = await response.json();

        if (!response.ok) throw new Error(result.message);

        await fetchDashboard();

    } catch (error) {
        alert(error.message);
    }
}

document.addEventListener("DOMContentLoaded", () => {
    initializeChart();

    $("modeSelect").addEventListener("change", event => {
        changeMode(event.target.value);
    });

    $("btnOn").addEventListener("click", () => controlPump(true));
    $("btnOff").addEventListener("click", () => controlPump(false));

    fetchDashboard();
    setInterval(fetchDashboard, 2000);
});
