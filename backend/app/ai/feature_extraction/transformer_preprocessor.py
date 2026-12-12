def extract_transformer_text(report):

    vulnerabilities = report.get("vulnerabilities", [])

    processed_findings = []

    for finding in vulnerabilities:

        if not isinstance(finding, dict):
            continue

        title = (
            finding.get("title")
            or finding.get("name")
            or finding.get("type")
            or (
                finding.get("description", "").split(".")[0][:120]
                if finding.get("description")
                else "Unknown Finding"
            )
        )

        header = finding.get("header", "")
        description = finding.get("description", "")
        evidence = finding.get("evidence", "")
        severity = finding.get("severity", "")
        category = finding.get("category") or finding.get("type", "")
        recommendation = finding.get("recommendation", "")
        validation_status = finding.get("validation_status", "")

        text = f"""
        Vulnerability: {title}
        Header: {header}
        Description: {description}
        Evidence: {evidence}
        Severity: {severity}
        Category: {category}
        Recommendation: {recommendation}
        Validation Status: {validation_status}
        """

        processed_findings.append(text.strip())

    return processed_findings