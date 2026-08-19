from playwright.sync_api import sync_playwright


with sync_playwright() as p:

    # =========================================================
    # 1. OPEN BROWSER
    # =========================================================

    context = p.chromium.launch_persistent_context(
        user_data_dir="./browser-data",
        headless=False
    )

    page = context.pages[0] if context.pages else context.new_page()

    page.goto("https://pms.plnbag.co.id/")


    # =========================================================
    # 2. LOGIN + NAVIGATE MANUALLY
    # =========================================================

    input(
        "\nLogin dan navigate ke "
        "Inventory → Inventory Stock → NEW STOCK.\n"
        "Setelah halaman New Stock terlihat, tekan ENTER..."
    )


    # =========================================================
    # 3. CURRENT PAGE
    # =========================================================

    print("\n========== CURRENT PAGE ==========")
    print("URL:", page.url)
    print("TITLE:", page.title())


    # =========================================================
    # 4. FIND SEARCH INPUT
    # =========================================================

    print("\n========== SEARCH INPUT ==========")

    search_input = page.get_by_label("Search")

    print("Search found:", search_input.count())

    if search_input.count() == 0:

        print("❌ Search input tidak ditemukan.")

        input("\nPress ENTER to close the browser...")
        raise SystemExit


    # =========================================================
    # 5. FIND PAGINATION
    # =========================================================

    pagination = page.locator(".v-data-footer__pagination")

    print("Pagination found:", pagination.count())

    if pagination.count() == 0:

        print("❌ Pagination tidak ditemukan.")

        input("\nPress ENTER to close the browser...")
        raise SystemExit


    # =========================================================
    # 6. SEARCH PART NUMBER
    # =========================================================

    # Untuk testing:
    # Ganti dengan part number yang memang TIDAK ADA
    # supaya kita bisa masuk ke CREATE.

    part_number = "TEST-NOT-EXIST-123456"

    print("\n========== SEARCH ==========")
    print("Searching:", part_number)


    # Simpan pagination sebelum search
    old_pagination = pagination.inner_text()

    print(
        "Pagination before search:",
        old_pagination
    )


    # Isi search
    search_input.fill(part_number)


    # =========================================================
    # 7. WAIT SEARCH RESULT
    # =========================================================

    try:

        page.wait_for_function(
            """
            (oldText) => {

                const el = document.querySelector(
                    '.v-data-footer__pagination'
                );

                return el && el.innerText !== oldText;
            }
            """,
            arg=old_pagination,
            timeout=10000
        )

    except Exception:

        print("\n❌ Search result tidak berubah.")

        print(
            "Current pagination:",
            pagination.inner_text()
        )

        input("\nPress ENTER to close the browser...")
        raise SystemExit


    # =========================================================
    # 8. READ PAGINATION
    # =========================================================

    new_pagination = pagination.inner_text()

    print("\n========== SEARCH RESULT ==========")

    print(
        "Pagination after search:",
        new_pagination
    )


    # Ambil angka setelah "of"
    try:

        result_count = int(
            new_pagination
            .split("of")[-1]
            .strip()
        )

    except ValueError:

        print(
            "❌ Tidak bisa membaca jumlah hasil."
        )

        input("\nPress ENTER to close the browser...")
        raise SystemExit


    print(
        "Result count:",
        result_count
    )


    # =========================================================
    # 9. RESULT = 0 → CREATE
    # =========================================================

    if result_count == 0:

        print("\n🟢 NO RESULT")
        print("→ Item belum ada.")
        print("→ NEXT STEP: CREATE")


        # -----------------------------------------------------
        # FIND ADD MATERIAL
        # -----------------------------------------------------

        add_material = page.get_by_text(
            "ADD MATERIAL",
            exact=True
        )

        print(
            "ADD MATERIAL found:",
            add_material.count()
        )


        if add_material.count() == 0:

            print(
                "❌ ADD MATERIAL button tidak ditemukan."
            )

            input(
                "\nPress ENTER to close the browser..."
            )

            raise SystemExit


        # -----------------------------------------------------
        # CLICK ADD MATERIAL
        # -----------------------------------------------------

        add_material.click()

        print(
            "✅ ADD MATERIAL clicked"
        )


        # -----------------------------------------------------
        # WAIT A LITTLE FOR FORM
        # -----------------------------------------------------

        page.wait_for_timeout(500)


        # =====================================================
        # 10. INSPECT CREATE FORM
        # =====================================================

        print(
            "\n========== CREATE FORM =========="
        )


        # -----------------------------------------------------
        # INPUTS
        # -----------------------------------------------------

        inputs = page.locator("input")

        print(
            "Input count:",
            inputs.count()
        )


        for i in range(inputs.count()):

            inp = inputs.nth(i)

            try:
                value = inp.input_value()
            except Exception:
                value = "<cannot read>"

            print(
                f"\nInput {i}:"
            )

            print(
                "  type        =",
                inp.get_attribute("type")
            )

            print(
                "  name        =",
                inp.get_attribute("name")
            )

            print(
                "  placeholder =",
                inp.get_attribute("placeholder")
            )

            print(
                "  value       =",
                value
            )


        # -----------------------------------------------------
        # TEXTAREAS
        # -----------------------------------------------------

        textareas = page.locator("textarea")

        print(
            "\nTextarea count:",
            textareas.count()
        )


        for i in range(textareas.count()):

            textarea = textareas.nth(i)

            print(
                f"\nTextarea {i}:"
            )

            print(
                "  placeholder =",
                textarea.get_attribute(
                    "placeholder"
                )
            )


        # -----------------------------------------------------
        # LABELS
        # -----------------------------------------------------

        print(
            "\n========== FORM LABELS =========="
        )

        labels = page.locator("label")

        print(
            "Label count:",
            labels.count()
        )


        for i in range(labels.count()):

            label = labels.nth(i)

            try:
                text = label.inner_text().strip()
            except Exception:
                text = ""

            if text:

                print(
                    f"Label {i}:",
                    repr(text)
                )


        # -----------------------------------------------------
        # BUTTONS
        # -----------------------------------------------------

        print(
            "\n========== FORM BUTTONS =========="
        )

        buttons = page.locator("button")

        print(
            "Button count:",
            buttons.count()
        )


        for i in range(buttons.count()):

            button = buttons.nth(i)

            try:
                text = button.inner_text().strip()
            except Exception:
                text = ""

            aria = button.get_attribute(
                "aria-label"
            )

            title = button.get_attribute(
                "title"
            )

            if text or aria or title:

                print(
                    f"\nButton {i}:"
                )

                print(
                    "  text  =",
                    repr(text)
                )

                print(
                    "  aria  =",
                    repr(aria)
                )

                print(
                    "  title =",
                    repr(title)
                )


    # =========================================================
    # 11. RESULT > 1
    # =========================================================

    elif result_count > 1:

        print(
            "\n🟡 MULTIPLE RESULTS"
        )

        print(
            f"→ Ditemukan {result_count} item."
        )

        print(
            "→ SKIP / NOTIFY USER"
        )


    # =========================================================
    # 12. RESULT = 1
    # =========================================================

    elif result_count == 1:

        print(
            "\n🔵 EXACTLY ONE RESULT"
        )

        print(
            "→ Inspecting item..."
        )


        # -----------------------------------------------------
        # GET TABLE ROWS
        # -----------------------------------------------------

        rows = page.locator("tr")

        print(
            "TR count:",
            rows.count()
        )


        if rows.count() < 2:

            print(
                "❌ Tidak menemukan data row."
            )

            input(
                "\nPress ENTER to close the browser..."
            )

            raise SystemExit


        # Row 0 = header
        # Row 1 = data

        row = rows.nth(1)


        # -----------------------------------------------------
        # GET TD
        # -----------------------------------------------------

        tds = row.locator("td")

        print(
            "TD count:",
            tds.count()
        )


        if tds.count() < 14:

            print(
                "❌ Struktur tabel tidak sesuai."
            )

            print(
                "Expected at least 14 TD."
            )

            input(
                "\nPress ENTER to close the browser..."
            )

            raise SystemExit


        # =====================================================
        # READ VALUES
        # =====================================================

        td7 = tds.nth(7).inner_text().strip()

        td8 = tds.nth(8).inner_text().strip()

        td9 = tds.nth(9).inner_text().strip()

        tags_td = tds.nth(10)


        print(
            "\n========== ITEM VALIDATION =========="
        )

        print(
            "TD 7 (Min Qty):",
            repr(td7)
        )

        print(
            "TD 8 (Interval):",
            repr(td8)
        )

        print(
            "TD 9 (Maximum Hour):",
            repr(td9)
        )


        # =====================================================
        # CHECK TAGS
        # =====================================================

        visible_tags = tags_td.locator(
            ".tags-chip"
        )

        overflow_tag = tags_td.locator(
            ".tags-overflow"
        )


        visible_count = (
            visible_tags.count()
        )


        overflow_count = 0


        if overflow_tag.count() > 0:

            overflow_text = (
                overflow_tag
                .inner_text()
                .strip()
            )


            if overflow_text.startswith("+"):

                overflow_count = int(
                    overflow_text
                    .replace("+", "")
                    .strip()
                )


        total_tag_count = (
            visible_count +
            overflow_count
        )


        print(
            "\n========== TAGS =========="
        )

        print(
            "Visible tags:",
            visible_count
        )


        for i in range(visible_count):

            tag_text = (
                visible_tags
                .nth(i)
                .inner_text()
                .strip()
            )

            print(
                f"Tag {i}:",
                repr(tag_text)
            )


        print(
            "Overflow:",
            overflow_count
        )

        print(
            "TOTAL TAGS:",
            total_tag_count
        )


        # =====================================================
        # STRICT VALIDATION
        # =====================================================

        values_valid = (

            td7 == "1"

            and

            td8 == "12.000 h"

            and

            td9 == "1 h"
        )


        tags_valid = (
            total_tag_count == 3
        )


        print(
            "\n========== VALIDATION RESULT =========="
        )


        print(
            "TD 7 == 1:",
            td7 == "1"
        )

        print(
            "TD 8 == 12.000 h:",
            td8 == "12.000 h"
        )

        print(
            "TD 9 == 1 h:",
            td9 == "1 h"
        )

        print(
            "Tag count == 3:",
            total_tag_count == 3
        )


        # =====================================================
        # FINAL DECISION
        # =====================================================

        if values_valid and tags_valid:

            print(
                "\n🟢 ALL CONDITIONS PASSED"
            )

            print(
                "→ Item memenuhi semua rule."
            )

            print(
                "→ NEXT STEP: DELETE → CREATE"
            )

        else:

            print(
                "\n🔴 CONDITIONS FAILED"
            )

            print(
                "→ Jangan delete."
            )

            print(
                "→ SKIP ITEM."
            )


    # =========================================================
    # 13. KEEP BROWSER OPEN
    # =========================================================

    input(
        "\nPress ENTER to close the browser..."
    )