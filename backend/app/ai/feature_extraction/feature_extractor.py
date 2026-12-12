def extract_vae_features(report):

    http = report.get("http_information", {})
    html = report.get("html_information", {})

    vulnerabilities = report.get("vulnerabilities", [])
    endpoints = report.get("endpoints", [])
    pages = report.get("discovered_pages", [])
    security_headers = report.get("security_headers", [])

    features = {

        "status_code": http.get("status_code", 0),

        "response_size": http.get("response_size", 0),

        "redirect_count": http.get("redirect_count", 0),

        "endpoint_count": len(endpoints),

        "page_count": len(pages),

        "form_count": len(html.get("forms", [])),

        "script_count": len(html.get("scripts", [])),

        "security_header_count": len(security_headers),

        "vulnerability_count": len(vulnerabilities)

    }

    return features