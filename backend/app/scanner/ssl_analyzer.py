import ssl
import socket

from datetime import datetime, timezone
from urllib.parse import urlparse


def analyze_ssl(url):

    results = {
        "target": url,
        "scanner": "SSL/TLS Analyzer",
        "findings": []
    }

    parsed_url = urlparse(url)

    # Check HTTPS availability

    if parsed_url.scheme.lower() != "https":

        results["findings"].append({
            "name": "HTTPS Not Used",
            "severity": "High",
            "evidence": "Website URL does not use HTTPS.",
            "recommendation": "Configure HTTPS using a valid TLS certificate."
        })

        return results

    hostname = parsed_url.hostname
    port = parsed_url.port or 443

    try:

        context = ssl.create_default_context()

        with socket.create_connection(
            (hostname, port),
            timeout=10
        ) as sock:

            with context.wrap_socket(
                sock,
                server_hostname=hostname
            ) as secure_socket:

                certificate = secure_socket.getpeercert()

                tls_version = secure_socket.version()

                # Check TLS version

                if tls_version not in ["TLSv1.2", "TLSv1.3"]:

                    results["findings"].append({
                        "name": "Outdated TLS Version",
                        "severity": "High",
                        "evidence": f"Detected TLS version: {tls_version}",
                        "recommendation": "Use TLS 1.2 or TLS 1.3."
                    })

                # Check certificate expiration

                expiry_date = datetime.strptime(
                    certificate["notAfter"],
                    "%b %d %H:%M:%S %Y %Z"
                ).replace(tzinfo=timezone.utc)

                current_time = datetime.now(timezone.utc)

                if expiry_date < current_time:

                    results["findings"].append({
                        "name": "Expired SSL/TLS Certificate",
                        "severity": "High",
                        "evidence": f"Certificate expired on {expiry_date}",
                        "recommendation": "Renew the TLS certificate."
                    })

                # Certificate issuer

                issuer = certificate.get("issuer")

                results["certificate"] = {
                    "issuer": str(issuer),
                    "expiry_date": str(expiry_date),
                    "tls_version": tls_version
                }

    except ssl.SSLCertVerificationError as e:

        results["findings"].append({
            "name": "Certificate Verification Failed",
            "severity": "High",
            "evidence": str(e),
            "recommendation": "Install a valid certificate issued by a trusted CA and ensure hostname matching."
        })

    except (socket.error, ssl.SSLError, ValueError) as e:

        results["findings"].append({
            "name": "SSL/TLS Connection Error",
            "severity": "Medium",
            "evidence": str(e),
            "recommendation": "Check the server's TLS configuration and connectivity."
        })

    return results


if __name__ == "__main__":

    url = input("Enter website URL: ")

    results = analyze_ssl(url)

    print("\n========== SSL/TLS ANALYSIS ==========\n")

    print("Target:", results["target"])

    if "certificate" in results:
        print("Certificate Information:")
        print(results["certificate"])

    print("\nFindings:")

    for finding in results["findings"]:

        print("\nName:", finding["name"])
        print("Severity:", finding["severity"])
        print("Evidence:", finding["evidence"])
        print("Recommendation:", finding["recommendation"])

    if not results["findings"]:
        print("No issues detected by the implemented checks.")