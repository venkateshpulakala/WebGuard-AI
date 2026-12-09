
def filter_false_positives(findings):

    filtered_findings = []

    for finding in findings:

        finding = finding.copy()

        validation_status = finding.get(
            "validation_status", "Needs Verification"
        )

        # Incomplete findings need manual review
        if validation_status == "Incomplete":

            finding["false_positive_status"] = "Suspicious"
            finding["false_positive_reason"] = (
                "Finding is missing required information."
            )

        # Findings without supporting evidence need review
        elif validation_status == "Needs Verification":

            finding["false_positive_status"] = "Needs Review"
            finding["false_positive_reason"] = (
                "Supporting evidence is unavailable."
            )

        else:

            finding["false_positive_status"] = "Not Flagged"
            finding["false_positive_reason"] = (
                "Supporting evidence is available."
            )

        filtered_findings.append(finding)

    return filtered_findings