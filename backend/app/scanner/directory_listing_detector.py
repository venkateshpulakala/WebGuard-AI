
import requests
from urllib.parse import urljoin


DIRECTORIES = [
    "/uploads/",
    "/images/",
    "/files/",
    "/backup/",
    "/assets/"
]


def is_directory_listing(content):

    content = content.lower()

    indicators = [
        "index of /",
        "parent directory",
        "directory listing for",
        "last modified",
        "name</a>"
    ]

    # Check whether multiple directory listing indicators exist
    matches = sum(
        1 for indicator in indicators
        if indicator in content
    )

    return matches >= 2


def analyze_directory_listing(base_url):

    results = {
        "target": base_url,
        "scanner": "Directory Listing Detector",
        "findings": []
    }

    session = requests.Session()

    for directory in DIRECTORIES:

        url = urljoin(
            base_url.rstrip("/") + "/",
            directory.lstrip("/")
        )

        try:

            response = session.get(
                url,
                timeout=10,
                allow_redirects=False,
                stream=True
            )

            print(
                f"{directory} -> HTTP {response.status_code}"
            )

            if response.status_code == 200:

                content = response.raw.read(
                    8192
                ).decode(
                    "utf-8",
                    errors="ignore"
                )

                content_type = response.headers.get(
                    "Content-Type", ""
                ).lower()

                if (
                    "text/html" in content_type
                    and is_directory_listing(content)
                ):

                    results["findings"].append({
                        "vulnerability": "Directory Listing Enabled",
                        "severity": "Medium",
                        "url": url,
                        "evidence": (
                            "The response contains directory listing "
                            "indicators."
                        )
                    })

            response.close()

        except requests.RequestException as error:

            print(
                f"Error checking {directory}: {error}"
            )

    session.close()

    return results
