import requests

from bs4 import BeautifulSoup

from urllib.parse import (
    urljoin,
    urlparse,
    urldefrag
)

from collections import deque


def crawl_website(start_url, max_pages=10):

    visited = set()

    queue = deque([start_url])

    parsed_start = urlparse(start_url)

    domain = parsed_start.netloc.lower()

    session = requests.Session()

    while queue and len(visited) < max_pages:

        current_url = queue.popleft()

        # Remove URL fragments

        current_url = urldefrag(current_url)[0]

        if current_url in visited:
            continue

        try:

            response = session.get(
                current_url,
                timeout=10,
                allow_redirects=True
            )

            # Check final URL after redirects

            final_url = urldefrag(response.url)[0]

            parsed_final = urlparse(final_url)

            # Do not crawl external redirect destinations

            if parsed_final.netloc.lower() != domain:

                continue

            if final_url in visited:
                continue

            visited.add(final_url)

            print("\nVisiting:", final_url)

            print("Status Code:", response.status_code)

            content_type = response.headers.get(
                "Content-Type", ""
            )

            # Process only HTML pages

            if "text/html" not in content_type.lower():

                continue

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            links = soup.find_all(
                "a",
                href=True
            )

            for link in links:

                href = link["href"]

                absolute_url = urljoin(
                    final_url,
                    href
                )

                absolute_url = urldefrag(absolute_url)[0]

                parsed_url = urlparse(absolute_url)

                # Allow only HTTP and HTTPS

                if parsed_url.scheme not in ["http", "https"]:
                    continue

                # Check internal links

                if parsed_url.netloc.lower() == domain:

                    if absolute_url not in visited:

                        queue.append(absolute_url)

        except requests.RequestException as error:

            print("Error:", error)

    session.close()

    print("\n========== CRAWLING COMPLETED ==========")

    print("Total Pages Visited:", len(visited))

    print("\nDiscovered Pages:")

    for url in visited:

        print(url)

    # Return discovered pages

    return list(visited)


if __name__ == "__main__":

    url = input("Enter website URL: ").strip()

    pages = crawl_website(
        url,
        max_pages=10
    )

    print("\nTotal Discovered Pages:", len(pages))