def analyze_security_headers(response):

    headers = response.headers

    findings = []

    # Security headers to check
    security_headers = {
        "Content-Security-Policy": {
            "severity": "Medium",
            "recommendation": "Configure a suitable Content-Security-Policy."
        },
        "Strict-Transport-Security": {
            "severity": "Medium",
            "recommendation": "Enable HTTP Strict Transport Security (HSTS) over HTTPS."
        },
        "X-Content-Type-Options": {
            "severity": "Low",
            "recommendation": "Set X-Content-Type-Options to nosniff."
        },
        "Referrer-Policy": {
            "severity": "Low",
            "recommendation": "Configure an appropriate Referrer-Policy."
        },
        "Permissions-Policy": {
            "severity": "Low",
            "recommendation": "Configure Permissions-Policy to restrict unnecessary browser features."
        }
    }

    # Check missing headers
    for header, details in security_headers.items():

        if header not in headers:

            findings.append({
                "type": "Missing Security Header",
                "header": header,
                "severity": details["severity"],
                "description": f"{header} header is missing.",
                "recommendation": details["recommendation"]
            })

    # Check Content Security Policy
    csp = headers.get("Content-Security-Policy")

    if csp:

        csp_lower = csp.lower()

        unsafe_directives = []

        if "unsafe-inline" in csp_lower:
            unsafe_directives.append("'unsafe-inline'")

        if "unsafe-eval" in csp_lower:
            unsafe_directives.append("'unsafe-eval'")

        if unsafe_directives:

            findings.append({
                "type": "Weak Content Security Policy",
                "header": "Content-Security-Policy",
                "severity": "Medium",
                "description": (
                    "CSP contains potentially unsafe directives: "
                    + ", ".join(unsafe_directives)
                ),
                "recommendation": (
                    "Avoid unsafe-inline and unsafe-eval where possible. "
                    "Use nonces or hashes for inline scripts."
                )
            })

    # Check HSTS configuration
    hsts = headers.get("Strict-Transport-Security")

    if hsts:

        if "max-age=" not in hsts.lower():

            findings.append({
                "type": "Weak HSTS Configuration",
                "header": "Strict-Transport-Security",
                "severity": "Low",
                "description": "HSTS header does not specify max-age.",
                "recommendation": "Configure an appropriate max-age value."
            })

    return findings