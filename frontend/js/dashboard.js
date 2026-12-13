// SCAN ACTIVITY CHART

const scanActivityCanvas = document.getElementById("scanActivityChart");

if (scanActivityCanvas) {

    new Chart(scanActivityCanvas, {

        type: "line",

        data: {

            labels: ["July", "August", "September", "October", "November", "December"],

            datasets: [{

                label: "Total Scans",

                data: [5, 12, 8, 18, 14, 25],

                borderColor: "#B7DB45",

                backgroundColor: "rgba(183, 219, 69, 0.15)",

                fill: true,

                tension: 0.4

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false

        }

    });

}


// VULNERABILITY DISTRIBUTION CHART

const vulnerabilityCanvas = document.getElementById("vulnerabilityChart");

if (vulnerabilityCanvas) {

    new Chart(vulnerabilityCanvas, {

        type: "doughnut",

        data: {

            labels: ["Critical", "High", "Medium", "Low", "Info"],

            datasets: [{

                data: [2, 5, 10, 15, 20],

                backgroundColor: [

                    "#E74C3C",
                    "#E67E22",
                    "#F1C40F",
                    "#2ECC71",
                    "#3498DB"

                ]

            }]

        },

        options: {

            responsive: true,

            maintainAspectRatio: false

        }

    });

}




// ==========================================
// LOAD DASHBOARD STATISTICS
// ==========================================

const DASHBOARD_API_URL = "http://127.0.0.1:8000";

async function loadDashboardStatistics() {

    try {

        const response = await fetch(
            `${DASHBOARD_API_URL}/statistics`
        );

        if (!response.ok) {
            throw new Error("Unable to fetch dashboard statistics");
        }

        const data = await response.json();

        document.getElementById("totalScans").textContent =
            data.total_scans;

        document.getElementById("completedScans").textContent =
            data.completed_scans;

        document.getElementById("failedScans").textContent =
            data.failed_scans;

        document.getElementById("runningScans").textContent =
            data.running_scans;

    } catch (error) {

        console.error("Dashboard Statistics Error:", error);

    }

}


// ==========================================
// DASHBOARD INITIALIZATION
// ==========================================

function refreshDashboard() {

    loadDashboardStatistics();

    loadRecentScans();

    loadVulnerabilityCharts();

}


// Load dashboard when application starts
document.addEventListener("DOMContentLoaded", () => {

    refreshDashboard();

});


// Refresh whenever user opens Dashboard
document.querySelectorAll('[data-page="dashboard"]').forEach(link => {

    link.addEventListener("click", () => {

        refreshDashboard();

    });

});



// ==========================================
// LOAD RECENT SCANS
// ==========================================

async function loadRecentScans() {

    const tableBody = document.getElementById("recentScansTableBody");

    tableBody.innerHTML = `
        <tr>
            <td colspan="5">Loading recent scans...</td>
        </tr>
    `;

    try {

        const response = await fetch(
            `${DASHBOARD_API_URL}/history?skip=0&limit=5`
        );

        if (!response.ok) {
            throw new Error("Unable to fetch recent scans");
        }

        const scans = await response.json();

        tableBody.innerHTML = "";

        if (scans.length === 0) {

            tableBody.innerHTML = `
                <tr>
                    <td colspan="5">No scans available.</td>
                </tr>
            `;

            return;
        }

        scans.forEach(scan => {

            const row = document.createElement("tr");

            const website = document.createElement("td");
            website.textContent = scan.url;

            const scanId = document.createElement("td");
            scanId.textContent = scan.scan_id;

            const status = document.createElement("td");
            status.textContent = scan.status;

            const date = document.createElement("td");
            date.textContent = scan.created_at
                ? new Date(scan.created_at).toLocaleDateString()
                : "-";

            const action = document.createElement("td");

            const button = document.createElement("button");
            button.textContent = "View Report";
            button.className = "scan-button";

            button.disabled = scan.status !== "completed";

            button.addEventListener("click", () => {

                document.querySelector('[data-page="history"]').click();

            });

            action.appendChild(button);

            row.append(
                website,
                scanId,
                status,
                date,
                action
            );

            tableBody.appendChild(row);

        });

    } catch (error) {

        console.error("Recent Scans Error:", error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="5">Unable to load recent scans.</td>
            </tr>
        `;

    }
}




// ==========================================
// VULNERABILITY CHARTS
// ==========================================

let severityChart = null;
let vulnerabilityTypeChart = null;


async function loadVulnerabilityCharts() {

    try {

        const response = await fetch(
            `${DASHBOARD_API_URL}/vulnerability-statistics`
        );

        if (!response.ok) {
            throw new Error("Unable to fetch vulnerability statistics");
        }

        const data = await response.json();

        createSeverityChart(data.severity_counts);

        createVulnerabilityTypeChart(data.vulnerability_types);

    } catch (error) {

        console.error("Vulnerability Chart Error:", error);

    }

}


// ==========================================
// SEVERITY DISTRIBUTION
// ==========================================

function createSeverityChart(counts) {

    const canvas = document.getElementById("severityChart");

    if (!canvas) return;

    if (severityChart) {
        severityChart.destroy();
    }

    severityChart = new Chart(canvas, {

        type: "doughnut",

        data: {
            labels: ["Critical", "High", "Medium", "Low", "Info"],

            datasets: [{
                data: [
                    counts.critical,
                    counts.high,
                    counts.medium,
                    counts.low,
                    counts.info
                ]
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false
        }

    });

}


// ==========================================
// VULNERABILITY TYPES
// ==========================================

function createVulnerabilityTypeChart(types) {

    const canvas = document.getElementById("vulnerabilityChart");

    if (!canvas) return;

    if (vulnerabilityTypeChart) {
        vulnerabilityTypeChart.destroy();
    }

    vulnerabilityTypeChart = new Chart(canvas, {

        type: "bar",

        data: {
            labels: Object.keys(types),

            datasets: [{
                label: "Detected Findings",
                data: Object.values(types)
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            indexAxis: "y",

            plugins: {
                legend: {
                    display: false
                }
            }
        }

    });

}