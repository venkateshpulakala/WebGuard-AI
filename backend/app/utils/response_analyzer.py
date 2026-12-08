def analyze_response(response):

    print("\n========== RESPONSE ANALYSIS ==========")

    # 1. Status Code
    print("\nStatus Code:", response.status_code)

    # 2. Final URL
    print("\nFinal URL:", response.url)

    # 3. Response Headers
    print("\nResponse Headers:")

    for header, value in response.headers.items():
        print(f"{header}: {value}")

    # 4. Content Type
    print("\nContent Type:",
          response.headers.get("Content-Type"))

    # 5. Server Information
    print("Server:",
          response.headers.get("Server"))

    # 6. Security Headers
    security_headers = [
        "Content-Security-Policy",
        "Strict-Transport-Security",
        "X-Content-Type-Options",
        "X-Frame-Options",
        "Referrer-Policy"
    ]

    print("\nSecurity Header Analysis:")

    for header in security_headers:

        value = response.headers.get(header)

        if value:
            print(f"[PRESENT] {header}: {value}")

        else:
            print(f"[MISSING] {header}")

    # 7. Response Body
    print("\nResponse Body Preview:")
    print(response.text[:500])

    print("\n========================================")