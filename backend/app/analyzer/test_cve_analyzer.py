from cve_analyzer import analyze_cves


technologies = {

    "Web Server": "Apache",

    "Backend Technology": "PHP"

}


results = analyze_cves(technologies)


print("\n========== CVE RESULTS ==========\n")

for result in results:

    print("CVE ID:", result["cve_id"])

    print("Technology:", result["technology"])

    print("CVSS Score:", result["cvss_score"])

    print("Severity:", result["severity"])

    print("Status:", result["status"])

    print("--------------------------------")

print("\nTotal CVE Results:", len(results))