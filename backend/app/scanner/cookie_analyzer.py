import requests


def analyze_cookies(response):

    findings = []

    cookies = response.cookies

    if not cookies:
        return findings

    for cookie in cookies:

        cookie_name = cookie.name
        issues = []

        # 1. Check Secure attribute
        if not cookie.secure:
            issues.append("Missing Secure attribute")

        # 2. Check HttpOnly attribute
        httponly = cookie.has_nonstandard_attr("HttpOnly")

        if not httponly:
            issues.append("Missing HttpOnly attribute")

        # 3. Check SameSite attribute
        samesite = cookie.get_nonstandard_attr("SameSite")

        if not samesite:
            issues.append("Missing SameSite attribute")

        # Report only cookies with security issues
        if issues:

            findings.append({
                "type": "Cookie Security Misconfiguration",
                "cookie_name": cookie_name,
                "severity": "Medium",
                "issues": issues,
                "description": (
                    f"Cookie '{cookie_name}' has the following "
                    f"security configuration issues."
                ),
                "recommendation": (
                    "Configure Secure, HttpOnly, and SameSite "
                    "attributes according to the cookie's purpose."
                )
            })

    return findings


def scan_cookies(url):

    try:
        response = requests.get(
            url,
            timeout=10,
            allow_redirects=True,
            headers={
                "User-Agent": "WebGuard-AI-Scanner/1.0"
            }
        )

        return analyze_cookies(response)

    except requests.RequestException as e:

        return [{
            "type": "Cookie Analysis Error",
            "severity": "Info",
            "description": str(e)
        }]