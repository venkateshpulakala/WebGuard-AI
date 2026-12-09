import json
import os

from datetime import datetime, timezone


# Reports directory

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

REPORT_DIR = os.path.join(
    BASE_DIR,
    "reports"
)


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

        "discovered_pages": [],

        "security_headers": {},

        "technologies": {},

        "dns_information": {},

        "scanner_results": {},

        "scanner_errors": {},

        # Phase 4 information

        "vulnerabilities": [],

        "cve_findings": [],

        "summary": {},

        "risk_assessment": {}

    }

    return report


def json_serializer(obj):

    if isinstance(obj, set):
        return sorted(list(obj))

    raise TypeError(
        f"Object of type {type(obj).__name__} is not JSON serializable"
    )


def save_scan_report(report):

    # Create reports directory

    os.makedirs(
        REPORT_DIR,
        exist_ok=True
    )

    # Generate unique filename

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d_%H%M%S_%f")

    filename = f"scan_report_{timestamp}.json"

    filepath = os.path.join(
        REPORT_DIR,
        filename
    )

    # Save JSON report

    with open(
        filepath,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
            default=json_serializer
        )

    print("\nReport saved successfully!")

    print("Location:", filepath)

    return filepath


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