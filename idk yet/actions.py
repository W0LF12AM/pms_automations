from playwright.sync_api import Page


def inspect_create_form(page: Page) -> None:
    """Print all inputs, textareas, and labels inside the ADD MATERIAL form."""

    page.wait_for_timeout(500)

    print("\n========== CREATE FORM ==========")

    inputs = page.locator("input")
    print("Input count:", inputs.count())

    for i in range(inputs.count()):
        inp = inputs.nth(i)
        print(
            f"Input {i}:",
            "type =", inp.get_attribute("type"),
            "| name =", inp.get_attribute("name"),
            "| placeholder =", inp.get_attribute("placeholder"),
            "| value =", inp.input_value()
        )

    textareas = page.locator("textarea")
    print("\nTextarea count:", textareas.count())

    for i in range(textareas.count()):
        print(
            f"Textarea {i}:",
            "placeholder =", textareas.nth(i).get_attribute("placeholder")
        )

    print("\n========== FORM LABELS ==========")
    labels = page.locator("label")
    print("Label count:", labels.count())

    for i in range(labels.count()):
        text = labels.nth(i).inner_text().strip()
        if text:
            print(f"Label {i}: {repr(text)}")


def _fill_field(container, possible_names: list[str], value: str) -> bool:
    """Cari dan isi field input berdasarkan beberapa variasi nama label/placeholder."""
    for name in possible_names:
        # 1. Cari by label
        inp = container.get_by_label(name, exact=False)
        if inp.count() > 0 and inp.first.is_visible():
            inp.first.fill(value)
            print(f"  ✓ Filled [{name}]: {repr(value)}")
            return True

        # 2. Cari by placeholder
        inp = container.get_by_placeholder(name, exact=False)
        if inp.count() > 0 and inp.first.is_visible():
            inp.first.fill(value)
            print(f"  ✓ Filled placeholder [{name}]: {repr(value)}")
            return True

        # 3. Cari by Vuetify input wrapper
        inp = container.locator(f".v-input:has-text('{name}') input")
        if inp.count() > 0 and inp.first.is_visible():
            inp.first.fill(value)
            print(f"  ✓ Filled v-input [{name}]: {repr(value)}")
            return True

    print(f"  ⚠ Field tidak ditemukan untuk: {possible_names}")
    return False


def _fill_tags(container, page: Page, tags: list[str]) -> bool:
    """Isi tags ke dalam input chip / combobox Vuetify."""
    tag_locators = [
        container.locator(".v-combobox input"),
        container.locator(".v-autocomplete input"),
        container.locator(".v-input:has-text('Tag') input"),
        container.get_by_label("Tag", exact=False),
        container.get_by_placeholder("Tag", exact=False),
    ]

    tag_input = None
    for loc in tag_locators:
        if loc.count() > 0 and loc.first.is_visible():
            tag_input = loc.first
            break

    if not tag_input:
        print("  ⚠ Input Tags tidak ditemukan.")
        return False

    print(f"  ✓ Mengisi {len(tags)} tags...")
    for tag in tags:
        if not tag or tag == "-":
            continue
        try:
            tag_input.fill(tag)
            page.wait_for_timeout(200)
            tag_input.press("Enter")
            page.wait_for_timeout(300)
            print(f"    - Tag ditambahkan: {repr(tag)}")
        except Exception as e:
            print(f"    - Gagal menambah tag {repr(tag)}: {e}")

    return True


def _click_save(container, page: Page) -> bool:
    """Klik tombol Save / Simpan."""
    save_btn = container.locator("button:has-text('Save'), button:has-text('SAVE')")
    if save_btn.count() == 0:
        save_btn = page.get_by_role("button", name="SAVE", exact=False)

    if save_btn.count() > 0 and save_btn.first.is_visible():
        save_btn.first.click()
        print("  ✓ Tombol SAVE berhasil diklik ✅")
        page.wait_for_timeout(1500)
        return True

    print("  ❌ Tombol Save tidak ditemukan.")
    return False


def create_material(page: Page, item: dict) -> bool:
    """
    Eksekusi alur lengkap pembuatan material baru:
    1. Klik ADD MATERIAL
    2. Isi form (item code, part name, part number, min qty, interval hour, maximum hour, tags)
    3. Klik SAVE
    """
    print("\n🟢 NO RESULT → MEMBUAT ITEM BARU")
    print(f"→ Item Code     : {item.get('item_code')}")
    print(f"→ Part Name     : {item.get('part_name')}")
    print(f"→ Part Number   : {item.get('part_number')}")
    print(f"→ Min Qty       : {item.get('min_qty')}")
    print(f"→ Interval Hour : {item.get('interval_hour')}")
    print(f"→ Maximum Hour  : {item.get('maximum_hour')}")
    print(f"→ Tags          : {item.get('tags')}")

    add_material = page.get_by_text("ADD MATERIAL", exact=True)
    if add_material.count() == 0:
        add_material = page.locator("button:has-text('ADD MATERIAL')")

    if add_material.count() == 0:
        print("❌ Button 'ADD MATERIAL' tidak ditemukan.")
        return False

    add_material.first.click()
    page.wait_for_timeout(800)

    # Dapatkan container modal dialog jika ada, fallback ke page
    dialog = page.locator(".v-dialog--active, .v-dialog, .v-card")
    container = dialog.first if (dialog.count() > 0 and dialog.first.is_visible()) else page

    # 1. Item Code (kalau kosong diisi "no part number")
    _fill_field(container, ["Item Code", "Kode Barang", "Code"], item.get("item_code", "no part number"))

    # 2. Part Name
    _fill_field(container, ["Part Name", "Nama Barang", "Part Description", "Material Name", "Name"], item.get("part_name", ""))

    # 3. Part Number
    _fill_field(container, ["Part Number", "Nomor Part", "Part No"], item.get("part_number", "-"))

    # 4. Min Qty = 1
    _fill_field(container, ["Min Qty", "Minimum Qty", "Min Quantity", "Minimum Quantity"], item.get("min_qty", "1"))

    # 5. Interval Hour = 12000
    _fill_field(container, ["Interval Hour", "Interval", "Interval (Hour)", "Interval (Jam)"], item.get("interval_hour", "12000"))

    # 6. Maximum Hour in Calendar = 1
    _fill_field(container, ["Maximum Hour in Calendar", "Maximum Hour", "Max Hour", "Max Hour in Calendar"], item.get("maximum_hour", "1"))

    # 7. Tags (part number, nama part, sub component)
    _fill_tags(container, page, item.get("tags", []))

    # 8. Klik SAVE
    saved = _click_save(container, page)
    return saved


def handle_no_result(page: Page, item: dict | None = None) -> None:
    """Item belum ada → panggil create_material jika data item tersedia, atau inspect form."""
    if item:
        create_material(page, item)
    else:
        print("\n🟢 NO RESULT")
        print("→ Item belum ada.")
        print("→ NEXT STEP: CREATE")

        add_material = page.get_by_text("ADD MATERIAL", exact=True)
        if add_material.count() > 0:
            add_material.click()
            print("Add Material clicked ✅")
            inspect_create_form(page)
        else:
            print("Add Material button not found ❌")


def handle_multiple_results(result_count: int) -> None:
    """Lebih dari 1 hasil → skip."""
    print("\n🟡 MULTIPLE RESULTS")
    print(f"→ Ditemukan {result_count} item.")
    print("→ SKIP / NOTIFY USER")


def handle_one_result(is_valid: bool) -> None:
    """1 hasil → cetak keputusan akhir berdasarkan hasil validasi."""
    if is_valid:
        print("\n🟢 ALL CONDITIONS PASSED")
        print("→ Item memenuhi semua rule.")
        print("→ NEXT STEP: DELETE → CREATE")
    else:
        print("\n🔴 CONDITIONS FAILED")
        print("→ Jangan delete.")
        print("→ SKIP ITEM.")
