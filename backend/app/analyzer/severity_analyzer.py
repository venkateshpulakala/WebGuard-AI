# backend/app/analyzer/severity_analyzer.py


SEVERITY_RULES = {

    # SSL/TLS
    "HTTPS Not Used": "High",
    "Outdated TLS Version": "High",
    "Expired SSL/TLS Certificate": "High",
    "Certificate Verification Failed": "High",
    "SSL/TLS Connection Error": "Medium",

    # CORS
    "Wildcard CORS Policy": "Low",
    "Insecure CORS Origin Reflection": "High",
    "Potential CORS Origin Reflection": "Medium",

    # Sensitive files
    "Sensitive File Exposure": "High",

    # Clickjacking
    "Potential Clickjacking Risk": "Medium",
    "Missing Clickjacking Protection": "Medium",

    # Directory listing
    "Directory Listing Enabled": "Medium",

    # Security headers
    "Content-Security-Policy": "Medium",
    "Strict-Transport-Security": "Medium",
    "X-Content-Type-Options": "Low",
    "Referrer-Policy": "Low",
    "Permissions-Policy": "Low"
}


VALID_SEVERITIES = {
    "Critical",
    "High",
    "Medium",
    "Low",
    "Info"
}


def analyze_severity(findings):

    analyzed_findings = []

    for finding in findings:

        finding = finding.copy()

        # Identify the finding
        name = finding.get("name", "")

        vulnerability = finding.get("vulnerability", "")

        finding_type = finding.get("type", "")

        header = finding.get("header", "")

        # Find the centralized severity rule
        severity = (
            SEVERITY_RULES.get(name)
            or SEVERITY_RULES.get(vulnerability)
            or SEVERITY_RULES.get(finding_type)
            or SEVERITY_RULES.get(header)
        )

        # Preserve existing severity if no rule exists
        if severity is None:

            existing_severity = finding.get("severity", "Info")

            if existing_severity in VALID_SEVERITIES:
                severity = existing_severity
            else:
                severity = "Info"

        finding["severity"] = severity

        analyzed_findings.append(finding)

    return analyzed_findings



def generate_severity_summary(findings):

    summary = {
        "total_vulnerabilities": len(findings),
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0,
        "info": 0
    }

    for finding in findings:
        severity = finding["severity"].lower()
        summary[severity] += 1

    return summary