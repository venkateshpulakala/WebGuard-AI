const API_BASE_URL = "http://127.0.0.1:8000";

console.log("SCAN.JS LOADED");

const scanForm = document.getElementById("scanForm");

if (scanForm) {

    scanForm.addEventListener("submit", async function(event) {

        event.preventDefault();
        event.stopPropagation();

        console.log("FORM SUBMISSION INTERCEPTED");

        const urlInput = document.getElementById("websiteUrl");
        const errorMessage = document.getElementById("urlError");
        const startButton = document.getElementById("startScanBtn");

        const url = urlInput.value.trim();

        errorMessage.textContent = "";

        try {

            startButton.disabled = true;
            startButton.textContent = "Validating...";

            // STEP 1: Validate URL

            const validationResponse = await fetch(
                `${API_BASE_URL}/validate-url`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ url: url })
                }
            );

            const validationData = await validationResponse.json();

            if (!validationResponse.ok) {
                throw new Error(
                    validationData.detail ||
                    validationData.message ||
                    "URL validation failed"
                );
            }

            console.log("Validation successful:", validationData);

            // STEP 2: Start scan

            startButton.textContent = "Starting Scan...";

            const scanResponse = await fetch(
                `${API_BASE_URL}/scan`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify({ url: url })
                }
            );

            const scanData = await scanResponse.json();

            if (!scanResponse.ok) {
                throw new Error(
                    scanData.detail ||
                    scanData.message ||
                    "Unable to start scan"
                );
            }

            console.log("Scan started:", scanData);

            // STEP 3: Display scan information

            document.getElementById("scanResult")
                .classList.remove("hidden");

            document.getElementById("scanId").textContent =
                scanData.scan_id;

            document.getElementById("scannedUrl").textContent = url;

            document.getElementById("scanStatus").textContent =
                scanData.status;

            document.getElementById("scanLoader").style.display = "block";

            document.getElementById("scanMessage").textContent = "";

            startButton.textContent = "Scan Running...";

            // STEP 4: Monitor scan

            monitorScan(scanData.scan_id);

        }

        catch (error) {

            console.error("Scan error:", error);

            errorMessage.textContent = error.message;

            startButton.disabled = false;
            startButton.textContent = "Start Security Scan →";

        }

    });

}


// MONITOR SCAN STATUS

async function monitorScan(scanId) {

    try {

        const response = await fetch(
            `${API_BASE_URL}/scan/${scanId}`
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Unable to retrieve scan status");
        }

        const statusElement = document.getElementById("scanStatus");
        const loader = document.getElementById("scanLoader");
        const message = document.getElementById("scanMessage");
        const startButton = document.getElementById("startScanBtn");

        statusElement.textContent = data.status;

        if (data.status === "running") {

            statusElement.className = "scan-running";

            setTimeout(() => {
                monitorScan(scanId);
            }, 3000);

        }

        else if (data.status === "completed") {

            statusElement.className = "scan-success";

            loader.style.display = "none";

            message.textContent =
                "Website security scan completed successfully.";

            message.className = "scan-success";

            startButton.disabled = false;
            startButton.textContent = "Start Security Scan →";

            // Load final report

            await loadScanReport(scanId);

        }

        else if (data.status === "failed") {

            statusElement.className = "scan-failed";

            loader.style.display = "none";

            message.textContent = "Website security scan failed.";

            startButton.disabled = false;
            startButton.textContent = "Start Security Scan →";

        }

        else {

            throw new Error("Unknown scan status: " + data.status);

        }

    }

    catch (error) {

        console.error("Monitoring error:", error);

        document.getElementById("scanMessage").textContent =
            "Unable to retrieve scan status. Check the backend.";

        document.getElementById("scanMessage").className = "scan-failed";

        document.getElementById("startScanBtn").disabled = false;
        document.getElementById("startScanBtn").textContent =
            "Start Security Scan →";

    }

}


// LOAD SCAN REPORT

async function loadScanReport(scanId) {

    try {

        const response = await fetch(
            `${API_BASE_URL}/report/${scanId}`
        );

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "Failed to fetch scan report");
        }

        const report = data.results;

        if (!report) {
            throw new Error("Report data is missing");
        }

        const summary = report.summary || {};
        const risk = report.risk_assessment || {};

        document.getElementById("scanReport")
            .classList.remove("hidden");

        document.getElementById("reportUrl").textContent =
            report.scan_information?.target_url || "-";

        document.getElementById("riskLevel").textContent =
            risk.risk_level || "-";

        document.getElementById("riskScore").textContent =
            risk.risk_score ?? "-";

        document.getElementById("totalVulnerabilities").textContent =
            summary.total_vulnerabilities ?? 0;

        document.getElementById("criticalCount").textContent =
            summary.critical ?? 0;

        document.getElementById("highCount").textContent =
            summary.high ?? 0;

        document.getElementById("mediumCount").textContent =
            summary.medium ?? 0;

        document.getElementById("lowCount").textContent =
            summary.low ?? 0;

        document.getElementById("infoCount").textContent =
            summary.info ?? 0;

        // Populate vulnerability table

        const tableBody = document.getElementById(
            "vulnerabilityTableBody"
        );

        tableBody.innerHTML = "";

        const vulnerabilities = report.vulnerabilities || [];

        vulnerabilities.forEach(vulnerability => {

            const row = document.createElement("tr");

            const name =
                vulnerability.name ||
                vulnerability.type ||
                vulnerability.cve_id ||
                "Unknown finding";

            const severity =
                (vulnerability.severity || "Info").toLowerCase();

            const description =
                vulnerability.description || "No description available";

            const validation =
                vulnerability.validation_status || "Not available";

            const cells = [name, severity.toUpperCase(), description, validation];

            cells.forEach(value => {

                const cell = document.createElement("td");
                cell.textContent = value;
                row.appendChild(cell);

            });

            tableBody.appendChild(row);

        });

        console.log("Scan report loaded successfully.");

    }

    catch (error) {

        console.error("Report error:", error);

        document.getElementById("scanMessage").textContent =
            "Scan completed, but the report could not be loaded.";

    }

}