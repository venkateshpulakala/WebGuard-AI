
import requests

NVD_API_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"


def analyze_cves(technologies):

    results = []

    for category, technology in technologies.items():

        if not technology:
            continue

        try:

            params = {
                "keywordSearch": technology,
                "resultsPerPage": 5
            }

            response = requests.get(
                NVD_API_URL,
                params=params,
                timeout=15
            )

            response.raise_for_status()

            data = response.json()

            for item in data.get("vulnerabilities", []):

                cve = item.get("cve", {})

                descriptions = cve.get("descriptions", [])

                description = next(
                    (
                        desc["value"]
                        for desc in descriptions
                        if desc.get("lang") == "en"
                    ),
                    "Description unavailable"
                )

                metrics = cve.get("metrics", {})

                cvss_score = None
                severity = "Unknown"

                for metric_type in [
                    "cvssMetricV40",
                    "cvssMetricV31",
                    "cvssMetricV30",
                    "cvssMetricV2"
                ]:

                    metric_list = metrics.get(metric_type, [])

                    if metric_list:

                        cvss_data = metric_list[0].get("cvssData", {})

                        cvss_score = cvss_data.get("baseScore")

                        severity = (
                            cvss_data.get("baseSeverity")
                            or metric_list[0].get("baseSeverity")
                            or "Unknown"
                        )

                        break

                results.append({

                    "category": category,
                    "technology": technology,
                    "cve_id": cve.get("id"),
                    "description": description,
                    "cvss_score": cvss_score,
                    "severity": severity,
                    "status": "Potential match - requires validation"

                })

        except requests.RequestException as error:

            print(f"CVE lookup failed for {technology}: {error}")

    return results
