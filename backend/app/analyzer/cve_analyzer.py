import os
import time
import requests
from dotenv import load_dotenv


NVD_API_URL = "https://services.nvd.nist.gov/rest/json/cves/2.0"

NVD_API_KEY = os.getenv("NVD_API_KEY")

RESULTS_PER_PAGE = 10

REQUEST_DELAY = 6 if not NVD_API_KEY else 0.6


def normalize_technology(technology):

    technology = str(technology).strip()

    if technology.lower().startswith("possible "):
        technology = technology[9:]

    return technology


def extract_cvss(metrics):

    metric_types = [
        "cvssMetricV40",
        "cvssMetricV31",
        "cvssMetricV30",
        "cvssMetricV2"
    ]

    for metric_type in metric_types:

        metric_list = metrics.get(metric_type, [])

        if not metric_list:
            continue

        metric = metric_list[0]

        cvss_data = metric.get("cvssData", {})

        score = cvss_data.get("baseScore")

        severity = (
            cvss_data.get("baseSeverity")
            or metric.get("baseSeverity")
            or "Unknown"
        )

        version = cvss_data.get("version", "Unknown")

        return {
            "cvss_score": score,
            "severity": severity,
            "cvss_version": version,
            "cvss_vector": cvss_data.get("vectorString")
        }

    return {
        "cvss_score": None,
        "severity": "Unknown",
        "cvss_version": None,
        "cvss_vector": None
    }


def search_nvd(technology):

    headers = {}

    if NVD_API_KEY:
        headers["apiKey"] = NVD_API_KEY

    params = {
        "keywordSearch": technology,
        "resultsPerPage": RESULTS_PER_PAGE,
        "noRejected": ""
    }

    response = requests.get(
        NVD_API_URL,
        params=params,
        headers=headers,
        timeout=20
    )

    response.raise_for_status()

    return response.json()


def analyze_cves(technologies):

    results = []

    seen_cves = set()

    if not isinstance(technologies, dict):
        return results

    for category, technology in technologies.items():

        if not technology:
            continue

        technology = normalize_technology(technology)

        try:

            print(f"Searching NVD for: {technology}")

            data = search_nvd(technology)

            vulnerabilities = data.get(
                "vulnerabilities", []
            )

            for item in vulnerabilities:

                cve = item.get("cve", {})

                cve_id = cve.get("id")

                if not cve_id or cve_id in seen_cves:
                    continue

                seen_cves.add(cve_id)

                descriptions = cve.get(
                    "descriptions", []
                )

                description = next(
                    (
                        desc.get("value")
                        for desc in descriptions
                        if desc.get("lang") == "en"
                    ),
                    "Description unavailable"
                )

                metrics = cve.get("metrics", {})

                cvss = extract_cvss(metrics)

                result = {

                    "category": category,

                    "technology": technology,
                
                    "cve_id": cve_id,

                    "description": description,

                    "cvss_score": cvss["cvss_score"],

                    "severity": cvss["severity"],

                    "cvss_version": cvss["cvss_version"],

                    "cvss_vector": cvss["cvss_vector"],

                    "published": cve.get("published"),

                    "last_modified": cve.get("lastModified"),

                    "vulnerability_status": cve.get(
                        "vulnStatus"
                    ),

                    "status": "Potential match - requires validation"

                }

                results.append(result)

            print(
                f"Found {len(vulnerabilities)} records "
                f"for {technology}"
            )

        except requests.RequestException as error:

            print(
                f"NVD request failed for {technology}: {error}"
            )

        except ValueError as error:

            print(
                f"Invalid NVD response for {technology}: {error}"
            )

        time.sleep(REQUEST_DELAY)

    return results