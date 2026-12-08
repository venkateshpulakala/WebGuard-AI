import requests

from response_analyzer import analyze_response

url = "https://example.com"

try:

    response = requests.get(
        url,
        timeout=10
    )

    analyze_response(response)

except requests.exceptions.RequestException as e:

    print("Error:", e)