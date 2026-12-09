
import requests
from urllib.parse import urljoin


SENSITIVE_FILES = [
    "/.env",
    "/.git/HEAD",
    "/config.php.bak",
    "/database.sql",
    "/wp-config.php.bak"
]


def is_sensitive_content(path, content):

    content = content.lower()

    # Check .env file indicators
    if path == "/.env":

        indicators = [
            "db_host=",
            "app_key=",
            "api_key=",
            "database_url=",
            "db_password="
        ]

        return any(item in content for item in indicators)

    # Check Git HEAD file
    if path == "/.git/HEAD":

        return content.strip().startswith("ref: refs/")

    # Check SQL database dump
    if path == "/database.sql":

        indicators = [
            "create table",
            "insert into",
            "mysqldump",
            "create database"
        ]

        return any(item in content for item in indicators)

    # Check PHP backup files
    if path in ["/config.php.bak", "/wp-config.php.bak"]:

        indicators = [
            "<?php",
            "db_password",
            "database_password",
            "define("
        ]

        return any(item in content for item in indicators)

    return False


def analyze_sensitive_files(base_url):

    results = {
        "target": base_url,
        "scanner": "Sensitive File Detector",
        "findings": []
    }

    session = requests.Session()

    for path in SENSITIVE_FILES:

        url = urljoin(base_url.rstrip("/") + "/", path.lstrip("/"))

        try:

            response = session.get(
                url,
                timeout=10,
                allow_redirects=False,
                stream=True
            )

            print(f"{path} -> HTTP {response.status_code}")

            if response.status_code == 200:

                content_type = response.headers.get(
                    "Content-Type", ""
                ).lower()

                # Read only a limited amount of content
                content = response.raw.read(4096).decode(
                    "utf-8",
                    errors="ignore"
                )

                # Avoid treating normal HTML pages as exposed files
                if "text/html" in content_type:
                    response.close()
                    continue

                if is_sensitive_content(path, content):

                    results["findings"].append({
                        "vulnerability": "Sensitive File Exposure",
                        "severity": "High",
                        "url": url,
                        "evidence": (
                            "The response contains content matching "
                            "the expected sensitive file format."
                        )
                    })

            response.close()

        except requests.RequestException as error:

            print(f"Error checking {path}: {error}")

    session.close()

    return results