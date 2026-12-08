from bs4 import BeautifulSoup, Comment


def analyze_html(html):

    soup = BeautifulSoup(html, "html.parser")

    results = {}

    # 1. Extract Forms
    forms_data = []

    forms = soup.find_all("form")

    for form in forms:

        form_info = {

            "action": form.get("action"),

            "method": form.get("method", "GET").upper(),

            "inputs": []

        }

        inputs = form.find_all("input")

        for field in inputs:

            input_info = {

                "type": field.get("type", "text"),

                "name": field.get("name"),

                "value": field.get("value")

            }

            form_info["inputs"].append(input_info)

        forms_data.append(form_info)

    results["forms"] = forms_data

    # 2. Extract Textareas
    textareas = soup.find_all("textarea")

    results["textareas"] = [

        textarea.get("name")

        for textarea in textareas

    ]

    # 3. Extract Buttons
    buttons = soup.find_all("button")

    results["buttons"] = [

        button.get_text(strip=True)

        for button in buttons

    ]

    # 4. Extract JavaScript Files
    scripts = soup.find_all("script")

    results["scripts"] = [

        script.get("src")

        for script in scripts

        if script.get("src")

    ]

    # 5. Extract HTML Comments
    comments = soup.find_all(

        string=lambda text: isinstance(text, Comment)

    )

    results["comments"] = [

        comment.strip()

        for comment in comments

    ]

    return results


if __name__ == "__main__":

    html = """

    <html>

    <body>

        <form action="/login" method="POST">

            <input type="text" name="username">

            <input type="password" name="password">

            <button type="submit">Login</button>

        </form>

        <textarea name="message"></textarea>

        <script src="/js/app.js"></script>

        <!-- Development environment -->

    </body>

    </html>

    """

    data = analyze_html(html)

    for category, information in data.items():

        print(f"\n{category.upper()}:")

        print(information)