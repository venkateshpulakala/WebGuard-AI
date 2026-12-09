import requests


def analyze_clickjacking(url, response=None):

    results = {
        "target": url,
        "scanner": "Clickjacking Detector",
        "findings": []
    }

    try:

        # Reuse existing response if available
        if response is None:
            response = requests.get(url, timeout=10)

        headers = response.headers

        x_frame_options = headers.get(
            "X-Frame-Options", ""
        ).strip().lower()

        csp = headers.get(
            "Content-Security-Policy", ""
        )

        frame_ancestors = None

        # Extract frame-ancestors directive

        for directive in csp.split(";"):

            directive = directive.strip()

            parts = directive.split(None, 1)

            if parts and parts[0].lower() == "frame-ancestors":

                frame_ancestors = (
                    parts[1].strip().lower()
                    if len(parts) > 1 else ""
                )

                break

        # Check CSP first

        if frame_ancestors is not None:

            # Wildcard or unrestricted schemes
            if (
                "*" in frame_ancestors.split()
                or "http:" in frame_ancestors.split()
                or "https:" in frame_ancestors.split()
            ):

                results["findings"].append({
                    "name": "Potential Clickjacking Risk",
                    "severity": "Medium",
                    "evidence": (
                        f"CSP frame-ancestors allows: "
                        f"{frame_ancestors}"
                    ),
                    "recommendation": (
                        "Restrict frame-ancestors to trusted origins."
                    )
                })

            else:

                print("CSP frame-ancestors protection detected.")

        # Check X-Frame-Options if CSP is absent

        elif x_frame_options in ["deny", "sameorigin"]:

            print("Clickjacking protection detected.")

        else:

            results["findings"].append({
                "name": "Missing Clickjacking Protection",
                "severity": "Medium",
                "evidence": (
                    "Neither effective X-Frame-Options nor "
                    "CSP frame-ancestors protection was detected."
                ),
                "recommendation": (
                    "Configure X-Frame-Options or CSP "
                    "frame-ancestors."
                )
            })

    except requests.RequestException as error:

        results["error"] = str(error)

    return results


if __name__ == "__main__":

    url = input("Enter website URL: ").strip()

    results = analyze_clickjacking(url)

    print("\n========== CLICKJACKING ANALYSIS ==========")

    print("Target:", results["target"])

    for finding in results["findings"]:
        print(finding)

    if "error" in results:
        print("Error:", results["error"])