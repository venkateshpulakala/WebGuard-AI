from urllib.parse import urlparse
import validators


def validate_url(url):

    # Step 1: Check whether URL is empty
    if not url:
        return False, "URL cannot be empty"

    # Step 2: Parse URL
    parsed_url = urlparse(url)

    # Step 3: Check HTTP or HTTPS
    if parsed_url.scheme not in ["http", "https"]:
        return False, "Only HTTP and HTTPS URLs are allowed"

    # Step 4: Check hostname
    if not parsed_url.hostname:
        return False, "Invalid hostname"

    # Step 5: Validate URL format
    if not validators.url(url):
        return False, "Invalid URL format"

    return True, "Valid URL"


# Testing
url = input("Enter website URL: ")

is_valid, message = validate_url(url)

print(message)