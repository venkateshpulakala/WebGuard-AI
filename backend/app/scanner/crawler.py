import requests

from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from collections import deque


def crawl_website(start_url, max_pages=10):

    visited = set()

    queue = deque([start_url])

    domain = urlparse(start_url).netloc

    while queue and len(visited) < max_pages:

        current_url = queue.popleft()

        if current_url in visited:
            continue

        try:

            response = requests.get(
                current_url,
                timeout=10
            )

            visited.add(current_url)

            print("\nVisiting:", current_url)

            print("Status Code:", response.status_code)

            # Parse HTML
            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            # Extract all anchor tags
            links = soup.find_all("a", href=True)

            for link in links:

                href = link["href"]

                # Convert relative URL to absolute URL
                absolute_url = urljoin(
                    current_url,
                    href
                )

                parsed_url = urlparse(absolute_url)

                # Check internal links
                if parsed_url.netloc == domain:

                    if absolute_url not in visited:

                        queue.append(absolute_url)

                else:

                    print("External Link:", absolute_url)

        except requests.exceptions.RequestException as e:

            print("Error:", e)

    print("\n========== CRAWLING COMPLETED ==========")

    print("Total Pages Visited:", len(visited))

    print("\nDiscovered Pages:")

    for url in visited:
        print(url)


if __name__ == "__main__":

    url = input("Enter website URL: ")

    crawl_website(url, max_pages=10)