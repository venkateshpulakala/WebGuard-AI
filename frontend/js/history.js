// ==========================================
// WEBGUARD AI - SCAN HISTORY
// ==========================================

const HISTORY_API_URL = "http://127.0.0.1:8000";

const HISTORY_LIMIT = 10;

let currentHistoryPage = 0;


// ==========================================
// LOAD SCAN HISTORY
// ==========================================

async function loadScanHistory() {

    const tableBody = document.getElementById("historyTableBody");
    const message = document.getElementById("historyMessage");

    tableBody.innerHTML = `
        <tr>
            <td colspan="6">Loading scan history...</td>
        </tr>
    `;

    message.textContent = "";

    try {

        const skip = currentHistoryPage * HISTORY_LIMIT;

        const response = await fetch(
            `${HISTORY_API_URL}/history?skip=${skip}&limit=${HISTORY_LIMIT}`
        );

        if (!response.ok) {
            throw new Error("Failed to fetch scan history");
        }

        const history = await response.json();

        displayScanHistory(history);

    } catch (error) {

        console.error("History Error:", error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="6">Unable to load scan history.</td>
            </tr>
        `;

        message.textContent = error.message;

    }
}


// ==========================================
// DISPLAY SCAN HISTORY
// ==========================================

function displayScanHistory(history) {

    const tableBody = document.getElementById("historyTableBody");

    tableBody.innerHTML = "";

    if (history.length === 0) {

        tableBody.innerHTML = `
            <tr>
                <td colspan="6">No scan history available.</td>
            </tr>
        `;

    } else {

        history.forEach(scan => {

            const row = document.createElement("tr");

            const website = document.createElement("td");
            website.textContent = scan.url;

            const scanId = document.createElement("td");
            scanId.textContent = scan.scan_id;

            const status = document.createElement("td");
            status.textContent = scan.status;

            const createdAt = document.createElement("td");
            createdAt.textContent = formatDate(scan.created_at);

            const completedAt = document.createElement("td");
            completedAt.textContent = scan.completed_at
                ? formatDate(scan.completed_at)
                : "-";

            const action = document.createElement("td");

            const reportButton = document.createElement("button");

            reportButton.textContent = "View Report";
            reportButton.className = "scan-button";

            reportButton.disabled = scan.status !== "completed";

            reportButton.addEventListener("click", () => {

    // Navigate to Reports page
    document.querySelector('[data-page="reports"]').click();

    // Load selected scan report
    loadHistoryReport(scan.scan_id);

});

            action.appendChild(reportButton);

            row.append(
                website,
                scanId,
                status,
                createdAt,
                completedAt,
                action
            );

            tableBody.appendChild(row);

        });

    }

    updateHistoryPagination(history);
}


// ==========================================
// FORMAT DATE
// ==========================================

function formatDate(dateValue) {

    if (!dateValue) {
        return "-";
    }

    return new Date(dateValue).toLocaleString();

}


// ==========================================
// UPDATE PAGINATION
// ==========================================

function updateHistoryPagination(history) {

    const previousButton = document.getElementById("previousHistoryBtn");
    const nextButton = document.getElementById("nextHistoryBtn");
    const pageInfo = document.getElementById("historyPageInfo");
    const total = document.getElementById("historyTotal");

    previousButton.disabled = currentHistoryPage === 0;

    nextButton.disabled = history.length < HISTORY_LIMIT;

    pageInfo.textContent = `Page ${currentHistoryPage + 1}`;

    const start = history.length === 0
        ? 0
        : currentHistoryPage * HISTORY_LIMIT + 1;

    const end = currentHistoryPage * HISTORY_LIMIT + history.length;

    total.textContent = `Showing ${start}-${end}`;

}


// ==========================================
// PAGINATION EVENTS
// ==========================================

document.getElementById("previousHistoryBtn").addEventListener("click", () => {

    if (currentHistoryPage > 0) {

        currentHistoryPage--;

        loadScanHistory();

    }

});


document.getElementById("nextHistoryBtn").addEventListener("click", () => {

    currentHistoryPage++;

    loadScanHistory();

});


// ==========================================
// REFRESH HISTORY
// ==========================================

document.getElementById("refreshHistoryBtn").addEventListener("click", () => {

    loadScanHistory();

});


// ==========================================
// NAVIGATION EVENTS
// ==========================================

document.querySelectorAll('[data-page="history"]').forEach(link => {

    link.addEventListener("click", () => {

        currentHistoryPage = 0;

        loadScanHistory();

    });

});


// VIEW ALL SCANS

document.getElementById("viewAllScans").addEventListener("click", (event) => {

    event.preventDefault();

    document.querySelector('[data-page="history"]').click();

});


// ==========================================
// LOAD REPORT INSIDE DASHBOARD
// ==========================================

async function loadHistoryReport(scanId) {

    const emptyState = document.getElementById("reportEmptyState");
    const reportContainer = document.getElementById("historyReport");

    emptyState.classList.remove("hidden");
    reportContainer.classList.add("hidden");

    emptyState.textContent = "Loading security report...";

    try {

        const response = await fetch(
            `${HISTORY_API_URL}/report/${encodeURIComponent(scanId)}`
        );

        if (!response.ok) {
            throw new Error("Unable to load report.");
        }

        const data = await response.json();

        // Backend returns the report inside the "report" key.
        const report = data.report ?? data.results ?? data;

        displayHistoryReport(report);

        emptyState.classList.add("hidden");
        reportContainer.classList.remove("hidden");

    } catch (error) {

        console.error("Report Error:", error);

        emptyState.textContent = error.message;

    }
}


// ==========================================
// DISPLAY REPORT
// ==========================================

function displayHistoryReport(report) {

    const summary = report.summary || {};
    const risk = report.risk_assessment || {};
    const vulnerabilities = report.vulnerabilities || [];

    const scanInfo = report.scan_information || {};

    // Website URL
    document.getElementById("historyReportUrl").textContent =
        scanInfo.url || report.url || "-";

    // Risk information
    document.getElementById("historyRiskLevel").textContent =
        risk.risk_level || risk.level || "-";

    document.getElementById("historyRiskScore").textContent =
        risk.risk_score ?? risk.score ?? "-";

    // Vulnerability counts
    const severityCounts = summary.severity_counts || {};

    document.getElementById("historyTotalVulnerabilities").textContent =
        summary.total_vulnerabilities ?? vulnerabilities.length;

    document.getElementById("historyCriticalCount").textContent =
        severityCounts.critical ?? 0;

    document.getElementById("historyHighCount").textContent =
        severityCounts.high ?? 0;

    document.getElementById("historyMediumCount").textContent =
        severityCounts.medium ?? 0;

    document.getElementById("historyLowCount").textContent =
        severityCounts.low ?? 0;

    // Vulnerability table
    const tableBody = document.getElementById(
        "historyVulnerabilityTableBody"
    );

    tableBody.innerHTML = "";

    if (!Array.isArray(vulnerabilities) || vulnerabilities.length === 0) {

        tableBody.innerHTML = `
            <tr>
                <td colspan="4">No vulnerabilities found.</td>
            </tr>
        `;

        return;
    }

    vulnerabilities.forEach(vulnerability => {

        const row = document.createElement("tr");

        const finding = document.createElement("td");
        finding.textContent =
            vulnerability.name ||
            vulnerability.title ||
            vulnerability.type ||
            "Unknown";

        const severity = document.createElement("td");
        severity.textContent = vulnerability.severity || "Info";

        const description = document.createElement("td");
        description.textContent =
            vulnerability.description || "-";

        const validation = document.createElement("td");
        validation.textContent =
            vulnerability.validation || "Not specified";

        row.append(finding, severity, description, validation);

        tableBody.appendChild(row);

    });
}