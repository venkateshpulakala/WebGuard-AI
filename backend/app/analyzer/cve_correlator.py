def correlate_cves(cve_findings, technologies):

    correlated_results = []

    if not isinstance(technologies, dict):
        return correlated_results

    detected_versions = technologies.get(
        "Detected Versions", {}
    )

    for cve in cve_findings:

        category = cve.get("category")
        cve_technology = cve.get("technology", "")

        detected_technology = technologies.get(category)

        if not isinstance(detected_technology, str):
            continue

        if cve_technology.lower() not in detected_technology.lower():
            continue

        version_info = detected_versions.get(category, {})

        result = cve.copy()

        result["correlation_status"] = "Technology matched"

        result["detected_technology"] = detected_technology

        result["detected_version"] = version_info.get("version")

        result["applicability"] = (
            "Requires version validation"
        )

        correlated_results.append(result)

    return correlated_results