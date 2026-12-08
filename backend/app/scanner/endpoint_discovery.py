import requests

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse


def discover_endpoints(url):

    endpoints = set()

    try:

        response = requests.get(
            url,
            timeout=10
        )

        response.raise_for_status()

        soup = BeautifulSoup(
            response.text,
            "html.parser"
        )

        # 1. Extract endpoints from links

        links = soup.find_all("a", href=True)

        for link in links:

            endpoint = urljoin(
                url,
                link["href"]
            )

            endpoints.add(endpoint)

        # 2. Extract endpoints from forms

        forms = soup.find_all("form")

        for form in forms:

            action = form.get("action")

            if action:

                endpoint = urljoin(url, action)

                endpoints.add(endpoint)

        # 3. Extract JavaScript file URLs

        scripts = soup.find_all("script", src=True)

        for script in scripts:

            script_url = urljoin(
                url,
                script["src"]
            )

            endpoints.add(script_url)

        return endpoints

    except requests.exceptions.RequestException as e:

        print("Error:", e)

        return set()


if __name__ == "__main__":

    website = input("Enter website URL: ")

    discovered = discover_endpoints(website)

    print("\nDiscovered Endpoints:\n")

    for endpoint in sorted(discovered):

        print(endpoint)

    print("\nTotal Endpoints:", len(discovered))