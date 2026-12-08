import json
import os
from datetime import datetime, timezone


REPORT_DIR = "reports"


def create_scan_report(url):

    report = {

        "scan_information": {

            "target_url": url,

            "scan_time": datetime.now(
                timezone.utc
            ).isoformat(),

            "status": "Started"

        },

        "http_information": {},

        "html_information": {},

        "endpoints": [],

        "security_headers": {},

        "technologies": {},

        "dns_information": {}

    }

    return report


def save_scan_report(report):

    os.makedirs(REPORT_DIR, exist_ok=True)

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S")

    filename = f"scan_report_{timestamp}.json"

    filepath = os.path.join(REPORT_DIR, filename)

    with open(filepath, "w", encoding="utf-8") as file:

        json.dump(report, file, indent=4)

    print("Report saved:", filepath)


if __name__ == "__main__":

    url = input("Enter website URL: ")

    report = create_scan_report(url)

    report["scan_information"]["status"] = "Completed"

    report["http_information"] = {
        "status_code": 200,
        "server": "nginx"
    }

    report["technologies"] = {
        "frontend": ["React"],
        "backend": ["PHP"]
    }

    report["endpoints"] = [
        "/login",
        "/register",
        "/products"
    ]

    report["security_headers"] = {
        "CSP": "Present",
        "HSTS": "Missing"
    }

    report["dns_information"] = {
        "A": ["93.184.216.34"],
        "MX": [],
        "NS": []
    }

    save_scan_report(report)