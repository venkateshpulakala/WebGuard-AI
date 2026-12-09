
SEVERITY_WEIGHTS = {
    "Critical": 10,
    "High": 7,
    "Medium": 4,
    "Low": 1,
    "Info": 0
}


def analyze_risk(findings):

    total_score = 0

    severity_counts = {
        "Critical": 0,
        "High": 0,
        "Medium": 0,
        "Low": 0,
        "Info": 0
    }

    for finding in findings:

        severity = finding.get("severity", "Info")

        if severity not in SEVERITY_WEIGHTS:
            severity = "Info"

        total_score += SEVERITY_WEIGHTS[severity]

        severity_counts[severity] += 1

    # Determine overall risk

    if severity_counts["Critical"] > 0:
        risk_level = "Critical"

    elif severity_counts["High"] > 0:
        risk_level = "High"

    elif severity_counts["Medium"] > 0:
        risk_level = "Medium"

    elif severity_counts["Low"] > 0:
        risk_level = "Low"

    else:
        risk_level = "Safe"

    return {
        "risk_score": total_score,
        "risk_level": risk_level,
        "severity_breakdown": severity_counts,
        "total_findings": len(findings)
    }
