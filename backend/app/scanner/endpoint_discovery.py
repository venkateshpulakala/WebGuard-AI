import requests
import re
from urllib.parse import urljoin, urlparse


def discover_endpoints(base_url):

    endpoints = set()

    try:
        response = requests.get(
            base_url,
            timeout=10,
            headers={
                "User-Agent": "WebGuard-AI-Scanner/1.0"
            }
        )

        # Add the main URL
        endpoints.add(base_url)

        # Extract URLs from HTML
        urls = re.findall(
            r'''(?:href|src|action)=["'](.*?)["']''',
            response.text,
            re.IGNORECASE
        )

        for url in urls:

            # Ignore empty and special URLs
            if not url or url.startswith((
                "#",
                "javascript:",
                "data:",
                "mailto:",
                "tel:"
            )):
                continue

            # Convert relative URLs into absolute URLs
            full_url = urljoin(base_url, url)

            parsed_url = urlparse(full_url)

            # Allow only HTTP and HTTPS
            if parsed_url.scheme not in ["http", "https"]:
                continue

            # Ignore URLs without a hostname
            if not parsed_url.netloc:
                continue

            endpoints.add(full_url)

    except requests.RequestException as e:
        print(f"Endpoint discovery error: {e}")

    return sorted(list(endpoints))