def get_priority(cvss_score):

    if cvss_score is None:
        return "Unknown"

    if cvss_score >= 9.0:
        return "Critical"

    elif cvss_score >= 7.0:
        return "High"

    elif cvss_score >= 4.0:
        return "Medium"

    elif cvss_score > 0:
        return "Low"

    return "None"


def prioritize_cves(cve_findings):

    prioritized = []

    for cve in cve_findings:

        score = cve.get("cvss_score")

        priority = get_priority(score)

        updated_cve = cve.copy()

        updated_cve["priority"] = priority

        updated_cve["applicability"] = (
            "Unconfirmed - requires version validation"
        )

        prioritized.append(updated_cve)

    # Sort highest priority first
    priority_order = {
        "Critical": 0,
        "High": 1,
        "Medium": 2,
        "Low": 3,
        "Unknown": 4,
        "None": 5
    }

    prioritized.sort(
        key=lambda item: priority_order.get(
            item["priority"], 5
        )
    )

    return prioritized