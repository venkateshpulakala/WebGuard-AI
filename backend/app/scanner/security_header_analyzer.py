def analyze_security_headers(response):

    headers = response.headers

    results = {}

    # 1. Content Security Policy

    csp = headers.get("Content-Security-Policy")

    if csp:

        results["CSP"] = {
            "status": "PRESENT",
            "value": csp
        }

    else:

        results["CSP"] = {
            "status": "MISSING"
        }

    # 2. HSTS

    hsts = headers.get("Strict-Transport-Security")

    if hsts:

        results["HSTS"] = {
            "status": "PRESENT",
            "value": hsts
        }

    else:

        results["HSTS"] = {
            "status": "MISSING"
        }

    # 3. X-Content-Type-Options

    content_type = headers.get("X-Content-Type-Options")

    if content_type and content_type.lower() == "nosniff":

        results["X-Content-Type-Options"] = {
            "status": "SECURE",
            "value": content_type
        }

    else:

        results["X-Content-Type-Options"] = {
            "status": "MISSING OR MISCONFIGURED",
            "value": content_type
        }

    # 4. X-Frame-Options

    frame_options = headers.get("X-Frame-Options")

    if frame_options:

        results["X-Frame-Options"] = {
            "status": "PRESENT",
            "value": frame_options
        }

    else:

        results["X-Frame-Options"] = {
            "status": "MISSING"
        }

    # 5. Referrer-Policy

    referrer = headers.get("Referrer-Policy")

    if referrer:

        results["Referrer-Policy"] = {
            "status": "PRESENT",
            "value": referrer
        }

    else:

        results["Referrer-Policy"] = {
            "status": "MISSING"
        }

    # 6. Permissions-Policy

    permissions = headers.get("Permissions-Policy")

    if permissions:

        results["Permissions-Policy"] = {
            "status": "PRESENT",
            "value": permissions
        }

    else:

        results["Permissions-Policy"] = {
            "status": "MISSING"
        }

    return results


def print_results(results):

    print("\n========== SECURITY HEADER ANALYSIS ==========\n")

    for header, information in results.items():

        print("Header:", header)

        for key, value in information.items():

            print(f"{key}: {value}")

        print("------------------------------------")


if __name__ == "__main__":

    import requests

    url = input("Enter website URL: ")

    try:

        response = requests.get(
            url,
            timeout=10
        )

        results = analyze_security_headers(response)

        print_results(results)

    except requests.exceptions.RequestException as e:

        print("Request Error:", e)