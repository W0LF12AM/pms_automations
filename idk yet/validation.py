from playwright.sync_api import Page


# Expected values
EXPECTED_MIN_QTY      = "1"
EXPECTED_INTERVAL     = "12.000 h"
EXPECTED_MAX_HOUR     = "1 h"
EXPECTED_TAG_COUNT    = 3

# Column indices (0-based)
COL_MIN_QTY    = 7
COL_INTERVAL   = 8
COL_MAX_HOUR   = 9
COL_TAGS       = 10
MIN_TD_COUNT   = 14


def get_data_row(page: Page):
    """
    Return the first data <tr> (index 1, since 0 is the header).
    Returns None if not found or table structure is wrong.
    """

    rows = page.locator("tr")
    print("TR count:", rows.count())

    if rows.count() < 2:
        print("❌ Tidak menemukan data row.")
        return None

    row = rows.nth(1)  # row 0 = header, row 1 = data
    tds = row.locator("td")
    print("TD count:", tds.count())

    if tds.count() < MIN_TD_COUNT:
        print(f"❌ Struktur tabel tidak sesuai. Expected at least {MIN_TD_COUNT} TD.")
        return None

    return tds


def read_tags(tds) -> int:
    """
    Count total tags (visible + overflow) in the tags cell.
    Prints a breakdown and returns the total count.
    """

    tags_td       = tds.nth(COL_TAGS)
    visible_tags  = tags_td.locator(".tags-chip")
    overflow_tag  = tags_td.locator(".tags-overflow")

    visible_count  = visible_tags.count()
    overflow_count = 0

    if overflow_tag.count() > 0:
        overflow_text = overflow_tag.inner_text().strip()
        if overflow_text.startswith("+"):
            overflow_count = int(overflow_text.replace("+", "").strip())

    total = visible_count + overflow_count

    print("\n========== TAGS ==========")
    print("Visible tags:", visible_count)

    for i in range(visible_count):
        print(f"Tag {i}:", repr(visible_tags.nth(i).inner_text().strip()))

    print("Overflow:", overflow_count)
    print("TOTAL TAGS:", total)

    return total


def validate_item(page: Page) -> bool:
    """
    Read TD values and tag count from the single result row,
    validate them against expected values, and return True if all pass.
    """

    tds = get_data_row(page)
    if tds is None:
        return False

    td7  = tds.nth(COL_MIN_QTY).inner_text().strip()
    td8  = tds.nth(COL_INTERVAL).inner_text().strip()
    td9  = tds.nth(COL_MAX_HOUR).inner_text().strip()

    print("\n========== ITEM VALIDATION ==========")
    print("TD 7  (Min Qty)   :", repr(td7))
    print("TD 8  (Interval)  :", repr(td8))
    print("TD 9  (Max Hour)  :", repr(td9))

    total_tags = read_tags(tds)

    values_valid = (
        td7 == EXPECTED_MIN_QTY
        and td8 == EXPECTED_INTERVAL
        and td9 == EXPECTED_MAX_HOUR
    )
    tags_valid = total_tags == EXPECTED_TAG_COUNT

    print("\n========== VALIDATION RESULT ==========")
    print(f"TD 7 == {EXPECTED_MIN_QTY}          :", td7 == EXPECTED_MIN_QTY)
    print(f"TD 8 == {EXPECTED_INTERVAL}  :", td8 == EXPECTED_INTERVAL)
    print(f"TD 9 == {EXPECTED_MAX_HOUR}          :", td9 == EXPECTED_MAX_HOUR)
    print(f"Tag count == {EXPECTED_TAG_COUNT}      :", tags_valid)

    return values_valid and tags_valid
