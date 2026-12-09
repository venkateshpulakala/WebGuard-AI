import re
import requests


def analyze_information_disclosure(response):

    results = {
        "target": response.url,
        "scanner": "Information Disclosure Analyzer",
        "findings": []
    }

    headers = response.headers

    content = response.text

    # Helper function

    def add_finding(name, severity, evidence, recommendation):

        results["findings"].append({
            "name": name,
            "severity": severity,
            "evidence": evidence,
            "recommendation": recommendation
        })

    # 1. Server Information Disclosure

    server = headers.get("Server")

    if server:

        add_finding(
            "Server Information Disclosure",
            "Low",
            f"Server header exposes: {server}",
            "Consider minimizing unnecessary server information."
        )

    # 2. Backend Technology Disclosure

    powered_by = headers.get("X-Powered-By")

    if powered_by:

        add_finding(
            "Technology Information Disclosure",
            "Low",
            f"X-Powered-By exposes: {powered_by}",
            "Remove unnecessary technology information from response headers."
        )

    # 3. Internal Path Disclosure

    path_pattern = r'/(?:home|var|usr|opt|srv|app)/[^\s<>"\']+'

    paths = re.findall(path_pattern, content)

    if paths:

        add_finding(
            "Internal Path Disclosure",
            "Medium",
            f"Internal paths detected: {paths[:3]}",
            "Avoid exposing internal filesystem paths in error messages."
        )

    # 4. Stack Trace Detection

    stack_patterns = [
        r"Traceback \(most recent call last\)",
        r"File \".*?\.py\"",
        r"at\s+[\w.$]+\([^)]*:\d+:\d+\)"
    ]

    for pattern in stack_patterns:

        if re.search(pattern, content, re.IGNORECASE):

            add_finding(
                "Stack Trace Disclosure",
                "Medium",
                "Possible application stack trace detected.",
                "Disable detailed error messages in production."
            )

            break

    # 5. Debug Information Detection

    debug_patterns = [
        r"DEBUG\s*=\s*True",
        r"APP_DEBUG\s*=\s*true",
        r"debug mode is on",
        r"development mode"
    ]

    for pattern in debug_patterns:

        if re.search(pattern, content, re.IGNORECASE):

            add_finding(
                "Debug Information Disclosure",
                "Medium",
                "Possible debug or development information detected.",
                "Disable debug mode and remove development information from production responses."
            )

            break

    return results


def print_results(results):

    print("\n========== INFORMATION DISCLOSURE ANALYSIS ==========\n")

    print("Target:", results["target"])

    print("Scanner:", results["scanner"])

    print("Total Findings:", len(results["findings"]))

    for finding in results["findings"]:

        print("\nName:", finding["name"])

        print("Severity:", finding["severity"])

        print("Evidence:", finding["evidence"])

        print("Recommendation:", finding["recommendation"])

        print("------------------------------------")


if __name__ == "__main__":

    url = input("Enter website URL: ")

    try:

        response = requests.get(
            url,
            timeout=10
        )

        results = analyze_information_disclosure(response)

        print_results(results)

    except requests.exceptions.RequestException as e:

        print("Request Error:", e)