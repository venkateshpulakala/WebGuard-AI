import requests


def fetch_website(url):

    try:

        response = requests.get(
            url,
            timeout=10
        )

        print("Status Code:", response.status_code)
        print("Final URL:", response.url)
        print("Headers:", response.headers)
        print("HTML Content:", response.text[:500])

    except requests.exceptions.Timeout:

        print("Error: Request timed out")

    except requests.exceptions.ConnectionError:

        print("Error: Unable to connect to website")

    except requests.exceptions.RequestException as e:

        print("Request Error:", e)


url = input("Enter website URL: ")

fetch_website(url)