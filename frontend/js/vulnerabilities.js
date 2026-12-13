const VULNERABILITY_API_URL = "http://127.0.0.1:8000";

let allVulnerabilities = [];

// Fetch vulnerabilities from backend
async function loadVulnerabilities() {

    const tableBody = document.getElementById(
        "allVulnerabilitiesTableBody"
    );

    try {

        const response = await fetch(
            `${VULNERABILITY_API_URL}/vulnerabilities`
        );

        if (!response.ok) {
            throw new Error("Failed to fetch vulnerabilities");
        }

        const data = await response.json();

        allVulnerabilities = data.vulnerabilities || [];

updateVulnerabilityStatistics(allVulnerabilities);

displayVulnerabilities(allVulnerabilities);

    } catch (error) {

        console.error("Vulnerability Error:", error);

        tableBody.innerHTML = `
            <tr>
                <td colspan="5">
                    Unable to load vulnerabilities.
                </td>
            </tr>
        `;
    }
}


// Display vulnerabilities in table
function displayVulnerabilities(vulnerabilities) {

    const tableBody = document.getElementById(
        "allVulnerabilitiesTableBody"
    );

    tableBody.innerHTML = "";

    if (vulnerabilities.length === 0) {

        tableBody.innerHTML = `
            <tr>
                <td colspan="5">
                    No vulnerabilities found.
                </td>
            </tr>
        `;

        return;
    }

    vulnerabilities.forEach(vulnerability => {

        const row = document.createElement("tr");

        const values = [
            vulnerability.website,
            vulnerability.finding,
            vulnerability.severity,
            vulnerability.description,
            formatScanDate(vulnerability.scan_date)
        ];

        values.forEach((value, index) => {

            const cell = document.createElement("td");

            cell.textContent = value || "-";

            if (index === 2) {
                cell.className =
                    `severity-badge severity-${String(value || "info").toLowerCase()}`;
            }

            row.appendChild(cell);
        });

        tableBody.appendChild(row);
    });
}


// Format scan date
function formatScanDate(date) {

    if (!date) return "-";

    return new Date(date).toLocaleString();
}


// Filter by severity
function filterVulnerabilities() {

    const severity = document.getElementById(
        "severityFilter"
    ).value;

    const searchText = document.getElementById(
        "vulnerabilitySearch"
    ).value.toLowerCase();

    const filtered = allVulnerabilities.filter(vulnerability => {

        const matchesSeverity =
            severity === "all" ||
            String(vulnerability.severity).toLowerCase() === severity;

        const matchesSearch =
            (vulnerability.website || "").toLowerCase().includes(searchText) ||
            (vulnerability.finding || "").toLowerCase().includes(searchText) ||
            (vulnerability.description || "").toLowerCase().includes(searchText);

        return matchesSeverity && matchesSearch;
    });

    displayVulnerabilities(filtered);
}


// Initialize page
document.addEventListener("DOMContentLoaded", () => {

    loadVulnerabilities();

    document.getElementById("severityFilter")
        .addEventListener("change", filterVulnerabilities);

    document.getElementById("vulnerabilitySearch")
        .addEventListener("input", filterVulnerabilities);

});


function updateVulnerabilityStatistics(vulnerabilities) {

    const counts = {
        critical: 0,
        high: 0,
        medium: 0,
        low: 0,
        info: 0
    };

    vulnerabilities.forEach(vulnerability => {

        const severity = String(
            vulnerability.severity || "info"
        ).toLowerCase();

        if (counts.hasOwnProperty(severity)) {
            counts[severity]++;
        } else {
            counts.info++;
        }
    });

    document.getElementById("allTotalCount").textContent =
        vulnerabilities.length;

    document.getElementById("allCriticalCount").textContent =
        counts.critical;

    document.getElementById("allHighCount").textContent =
        counts.high;

    document.getElementById("allMediumCount").textContent =
        counts.medium;

    document.getElementById("allLowCount").textContent =
        counts.low;

    document.getElementById("allInfoCount").textContent =
        counts.info;
}