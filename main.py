from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    context = p.chromium.launch_persistent_context(
        user_data_dir="./browser-data",
        headless=False
    )

    page = context.pages[0] if context.pages else context.new_page()

    page.goto("https://pms.plnbag.co.id/")

    input(
        "Login dan navigate ke Inventory → Inventory Stock → NEW STOCK. "
        "Setelah halaman New Stock terlihat, tekan ENTER di terminal..."
    )

    print("\n========== CURRENT PAGE ==========")
    print("URL:", page.url)
    print("TITLE:", page.title())

    print("\n========== SEARCH ==========")

    inputs = page.locator("input")

    print("Number of input elements:", inputs.count())

    for i in range(inputs.count()):
        element = inputs.nth(i)

        print(
            f"Input {i}:",
            "placeholder =", element.get_attribute("placeholder"),
            "| type =", element.get_attribute("type"),
            "| name =", element.get_attribute("name")
        )

    print("\n========== SEARCH TEXT ELEMENTS ==========")

    search_elements = page.get_by_text("Search", exact=True)

    print("Search elements found:", search_elements.count())

    for i in range(search_elements.count()):
        element = search_elements.nth(i)

        print(
            f"Search element {i}:",
            element.evaluate("(el) => el.outerHTML")
        )

    print("\n========== SEARCH INPUT ==========")

    search_input = page.get_by_label("Search")

    print("Found:", search_input.count())

    if search_input.count() > 0:
        print("Type:", search_input.get_attribute("type"))
        print("Value:", search_input.input_value())

        search_input.fill("1500,1")
        print("value after : ", search_input.input_value())

    input("\nPress ENTER to close the browser...")