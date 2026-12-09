import requests

from bs4 import BeautifulSoup


def detect_technologies(url, response=None):

    results = {}

    try:

        # Reuse existing response

        if response is None:

            response = requests.get(
                url,
                timeout=10
            )

        headers = response.headers

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        # 1. Detect Web Server

        server = headers.get("Server")

        if server:

            results["Web Server"] = server

        # 2. Detect Backend Information

        powered_by = headers.get("X-Powered-By")

        if powered_by:

            results["Backend Technology"] = powered_by

        # 3. Detect CMS using Meta Generator

        generator = soup.find(
            "meta",
            attrs={"name": "generator"}
        )

        if generator:

            results["CMS"] = generator.get("content")

        # 4. Detect Frontend Technologies

        scripts = soup.find_all(
            "script",
            src=True
        )

        script_sources = [

            script.get("src").lower()

            for script in scripts

        ]

        if any("react" in src for src in script_sources):

            results["Frontend"] = "Possible React"

        elif any("vue" in src for src in script_sources):

            results["Frontend"] = "Possible Vue.js"

        elif any("angular" in src for src in script_sources):

            results["Frontend"] = "Possible Angular"

        # 5. Detect Backend Technology using Cookies

        cookies = response.cookies

        cookie_names = [
            cookie.name
            for cookie in cookies
        ]

        if "PHPSESSID" in cookie_names:

            results["Backend Language"] = "Possible PHP"

        if "JSESSIONID" in cookie_names:

            results["Backend Technology"] = "Possible Java application"

        return results

    except requests.RequestException as error:

        print("Request Error:", error)

        return {}


if __name__ == "__main__":

    url = input("Enter website URL: ")

    technologies = detect_technologies(url)

    print("\n========== TECHNOLOGY DETECTION ==========\n")

    if technologies:

        for category, technology in technologies.items():

            print(category, ":", technology)

    else:

        print("No technologies detected.")

    print("\n==========================================")