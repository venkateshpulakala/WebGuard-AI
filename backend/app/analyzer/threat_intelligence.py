
import requests


EPSS_API = "https://api.first.org/data/v1/epss"

KEV_API = (
    "https://www.cisa.gov/sites/default/files/feeds/"
    "known_exploited_vulnerabilities.json"
)


def get_epss_scores(cve_ids):

    if not cve_ids:
        return {}

    try:
        response = requests.get(
            EPSS_API,
            params={"cve": ",".join(cve_ids)},
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        results = {}

        for item in data.get("data", []):

            results[item["cve"]] = {
                "epss_score": float(item["epss"]),
                "epss_percentile": float(item["percentile"]),
                "epss_date": item.get("date")
            }

        return results

    except requests.RequestException as error:

        print("EPSS API error:", error)

        return {}


def get_kev_catalog():

    try:
        response = requests.get(
            KEV_API,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        return {
            item["cveID"]: item
            for item in data.get("vulnerabilities", [])
        }

    except requests.RequestException as error:

        print("CISA KEV API error:", error)

        return {}


def enrich_threat_intelligence(cve_findings):

    enriched_results = []

    cve_ids = [
        cve.get("cve_id")
        for cve in cve_findings
        if cve.get("cve_id")
    ]

    epss_data = get_epss_scores(cve_ids)

    kev_catalog = get_kev_catalog()

    for cve in cve_findings:

        result = cve.copy()

        cve_id = result.get("cve_id")

        # EPSS information
        epss = epss_data.get(cve_id, {})

        result["epss_score"] = epss.get("epss_score")

        result["epss_percentile"] = epss.get(
            "epss_percentile"
        )

        result["epss_date"] = epss.get("epss_date")

        # CISA KEV information
        kev = kev_catalog.get(cve_id)

        result["known_exploited"] = kev is not None

        if kev:

            result["kev_date_added"] = kev.get("dateAdded")

            result["known_ransomware_campaign_use"] = (
                kev.get("knownRansomwareCampaignUse")
            )

            result["kev_required_action"] = (
                kev.get("requiredAction")
            )

        else:

            result["kev_date_added"] = None

            result["known_ransomware_campaign_use"] = None

            result["kev_required_action"] = None

        enriched_results.append(result)

    return enriched_results
