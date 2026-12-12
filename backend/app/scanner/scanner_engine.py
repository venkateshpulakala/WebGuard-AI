import requests

from urllib.parse import urlparse
from datetime import datetime, timezone

# Phase 4 analyzers
from app.analyzer.severity_analyzer import analyze_severity
from app.analyzer.vulnerability_validator import validate_vulnerabilities
from app.analyzer.false_positive_filter import filter_false_positives
from app.analyzer.risk_analyzer import analyze_risk
from app.analyzer.cve_analyzer import analyze_cves
from app.analyzer.cve_prioritizer import prioritize_cves
from app.analyzer.cve_correlator import correlate_cves
from app.analyzer.threat_intelligence import enrich_threat_intelligence
from app.ai.ai_integration import integrate_ai_models

# Scanner modules
from .clickjacking_detector import analyze_clickjacking
from .cookie_analyzer import analyze_cookies
from .cors_analyzer import analyze_cors
from .crawler import crawl_website
from .directory_listing_detector import analyze_directory_listing
from .dns_analyzer import get_dns_records
from .endpoint_discovery import discover_endpoints
from .html_analyzer import analyze_html
from .information_disclosure import analyze_information_disclosure
from .information_storage import create_scan_report, save_scan_report
from .security_header_analyzer import analyze_security_headers
from .sensitive_file_detector import analyze_sensitive_files
from .ssl_analyzer import analyze_ssl
from .technology_detector import detect_technologies


def run_scanner(url):

    print("\n========== WEBGUARD AI SCANNER ==========\n")

    report = create_scan_report(url)

    findings = []

    # 1. Validate URL

    parsed_url = urlparse(url)

    if (
        parsed_url.scheme not in ["http", "https"]
        or not parsed_url.hostname
    ):

        report["scan_information"]["status"] = "Failed"
        report["scan_information"]["error"] = "Invalid URL"

        save_scan_report(report)

        return report

    # 2. Fetch website response

    try:

        response = requests.get(
            url,
            timeout=10,
            headers={
                "User-Agent": "WebGuardAI/1.0"
            }
        )

        response.raise_for_status()

    except requests.RequestException as error:

        report["scan_information"]["status"] = "Failed"
        report["scan_information"]["error"] = str(error)

        save_scan_report(report)

        return report

    # 3. Store HTTP information

    report["http_information"] = {

        "status_code": response.status_code,
        "final_url": response.url,
        "content_type": response.headers.get("Content-Type"),
        "server": response.headers.get("Server")

    }

    # 4. Execute scanner modules

    def execute_scanner(name, function, *args):

        try:

            print(f"\nRunning {name}...")

            result = function(*args)

            report["scanner_results"][name] = result

            # Handle list-based findings

            if isinstance(result, list):

                findings.extend(
                    item for item in result
                    if isinstance(item, dict)
                    and "severity" in item
                )

            # Handle dictionary-based findings

            elif isinstance(result, dict):

                module_findings = result.get("findings", [])

                if isinstance(module_findings, list):

                    findings.extend(
                        item for item in module_findings
                        if isinstance(item, dict)
                        and "severity" in item
                    )

                if "error" in result:

                    report["scanner_errors"][name] = result["error"]

            return result

        except Exception as error:

            print(f"Error in {name}: {error}")

            report["scanner_errors"][name] = str(error)

            return None

    # 5. Security headers

    header_results = execute_scanner(
        "security_headers",
        analyze_security_headers,
        response
    )

    if header_results is not None:

        report["security_headers"] = header_results

    # 6. Cookie analysis

    execute_scanner(
        "cookies",
        analyze_cookies,
        response
    )

    # 7. Clickjacking

    execute_scanner(
        "clickjacking",
        analyze_clickjacking,
        response.url,
        response
    )

    # 8. CORS

    execute_scanner(
        "cors",
        analyze_cors,
        response.url
    )

    # 9. Information disclosure

    execute_scanner(
        "information_disclosure",
        analyze_information_disclosure,
        response
    )

    # 10. Sensitive file detection

    execute_scanner(
        "sensitive_files",
        analyze_sensitive_files,
        response.url
    )

    # 11. Directory listing

    execute_scanner(
        "directory_listing",
        analyze_directory_listing,
        response.url
    )

    # 12. SSL/TLS

    execute_scanner(
        "ssl",
        analyze_ssl,
        response.url
    )

    # 13. Technology detection

    technology_results = execute_scanner(
        "technology_detection",
        detect_technologies,
        response.url,
        response
    )

    if technology_results is not None:

        report["technologies"] = technology_results

    # 14. CVE Analysis

    cve_results = []

    if technology_results:

        # Keep only string-based technology information.
        # Exclude nested version metadata.

        cve_technologies = {
            category: technology
            for category, technology in technology_results.items()
            if isinstance(technology, str)
        }

        cve_results = execute_scanner(
            "cve_analysis",
            analyze_cves,
            cve_technologies
        )

    report["cve_findings"] = (
        cve_results if cve_results is not None else []
    )


    report["correlated_cve_findings"] = correlate_cves(
        report["cve_findings"],
        technology_results
    )


    report["prioritized_cve_findings"] = prioritize_cves(
        report["cve_findings"]
    )

    report["threat_intelligence"] = enrich_threat_intelligence(
        report["cve_findings"]
    )


    # 15. DNS analysis

    domain = urlparse(response.url).hostname

    dns_results = execute_scanner(
        "dns",
        get_dns_records,
        domain
    )

    if dns_results is not None:

        report["dns_information"] = dns_results

    # 16. HTML analysis

    html_results = execute_scanner(
        "html_analysis",
        analyze_html,
        response.text
    )

    if html_results is not None:

        report["html_information"] = html_results

    # 17. Endpoint discovery

    endpoint_results = execute_scanner(
        "endpoint_discovery",
        discover_endpoints,
        response.url
    )

    if endpoint_results is not None:

        report["endpoints"] = sorted(endpoint_results)

    # 18. Website crawling

    crawling_results = execute_scanner(
        "website_crawling",
        crawl_website,
        response.url,
        10
    )

    if crawling_results is not None:

        report["discovered_pages"] = crawling_results

    # 19. Centralized severity analysis

    findings = analyze_severity(findings)

    # 20. Vulnerability validation

    findings = validate_vulnerabilities(findings)

    # 21. False positive analysis

    findings = filter_false_positives(findings)

    # 22. Store final vulnerabilities

    report["vulnerabilities"] = findings

    report["ai_analysis"] = integrate_ai_models(report)

    # 23. Calculate severity counts

    report["summary"] = {

        "total_vulnerabilities": len(findings),

        "critical": sum(
            1 for finding in findings
            if finding.get("severity", "").lower() == "critical"
        ),

        "high": sum(
            1 for finding in findings
            if finding.get("severity", "").lower() == "high"
        ),

        "medium": sum(
            1 for finding in findings
            if finding.get("severity", "").lower() == "medium"
        ),

        "low": sum(
            1 for finding in findings
            if finding.get("severity", "").lower() == "low"
        ),

        "info": sum(
            1 for finding in findings
            if finding.get("severity", "").lower() == "info"
        )

    }

    # 24. Risk assessment

    report["risk_assessment"] = analyze_risk(findings)

    # 25. Complete scan

    report["scan_information"]["status"] = "Completed"

    report["scan_information"]["scan_time"] = (
        datetime.now(timezone.utc).isoformat()
    )

    # 26. Save report

    save_scan_report(report)

    # 27. Display summary

    print("\n========== SCAN COMPLETED ==========\n")

    print("Target:", url)

    print(
        "Total Vulnerabilities:",
        report["summary"]["total_vulnerabilities"]
    )

    print("Critical:", report["summary"]["critical"])

    print("High:", report["summary"]["high"])

    print("Medium:", report["summary"]["medium"])

    print("Low:", report["summary"]["low"])

    print("Info:", report["summary"]["info"])

    print("Potential CVE Matches:", len(report["cve_findings"]))

    print("Scanner Errors:", len(report["scanner_errors"]))

    print("\n====================================")

    return report


# MAIN EXECUTION

if __name__ == "__main__":

    website = input("Enter website URL: ").strip()

    results = run_scanner(website)

    print("\nScan Status:", results["scan_information"]["status"])