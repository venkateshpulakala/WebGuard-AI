import requests

from urllib.parse import urlparse


def analyze_cors(url):

    results = {
        "target": url,
        "scanner": "CORS Analyzer",
        "findings": []
    }

    test_origin = "https://untrusted.example"

    try:

        response = requests.get(
            url,
            headers={
                "Origin": test_origin
            },
            timeout=10
        )

        headers = response.headers

        allowed_origin = headers.get(
            "Access-Control-Allow-Origin"
        )

        credentials = headers.get(
            "Access-Control-Allow-Credentials",
            ""
        ).lower()

        if not allowed_origin:

            print("CORS header not found.")

            return results

        # Check wildcard origin

        if allowed_origin == "*":

            results["findings"].append({

                "name": "Wildcard CORS Policy",

                "severity": "Low",

                "evidence": "Access-Control-Allow-Origin is set to *.",

                "recommendation": (
                    "Restrict allowed origins if the API "
                    "contains sensitive information."
                )

            })

        # Check arbitrary origin reflection

        elif allowed_origin == test_origin:

            if credentials == "true":

                results["findings"].append({

                    "name": "Insecure CORS Origin Reflection",

                    "severity": "High",

                    "evidence": (
                        "The server reflects an arbitrary Origin "
                        "and allows credentials."
                    ),

                    "recommendation": (
                        "Use an explicit allowlist of trusted origins."
                    )

                })

            else:

                results["findings"].append({

                    "name": "Potential CORS Origin Reflection",

                    "severity": "Medium",

                    "evidence": (
                        "The server reflects the supplied untrusted Origin."
                    ),

                    "recommendation": (
                        "Validate Origin against a trusted allowlist."
                    )

                })

        else:

            print("Specific CORS origin detected:", allowed_origin)

    except requests.RequestException as error:

        results["error"] = str(error)

    return results


if __name__ == "__main__":

    website = input("Enter website URL: ").strip()

    parsed = urlparse(website)

    if parsed.scheme not in ["http", "https"] or not parsed.hostname:

        print("Invalid URL")

    else:

        results = analyze_cors(website)

        print("\n========== CORS ANALYSIS ==========")

        for finding in results["findings"]:
            print(finding)

        if "error" in results:
            print("Error:", results["error"])