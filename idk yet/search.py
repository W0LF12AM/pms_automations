import time
from playwright.sync_api import Page


PAGINATION_SELECTOR = ".v-data-footer__pagination"


def wait_for_table_ready(page: Page, timeout: int = 15000) -> str:
    """
    Tunggu hingga tabel selesai loading awal dan menampilkan data.
    Mengembalikan teks pagination yang valid (bukan '–').
    """
    print("⏳ Menunggu tabel selesai dimuat...")

    try:
        page.wait_for_function(
            """
            () => {
                const pag = document.querySelector('.v-data-footer__pagination');
                if (!pag) return false;
                const text = pag.innerText.trim();
                // Siap jika teks bukan kosong dan bukan dash '–' / '-'
                return text !== '' && text !== '–' && text !== '-';
            }
            """,
            timeout=timeout
        )
    except Exception:
        print("⚠ Timeout menunggu pagination awal, melanjutkan dengan status saat ini.")

    pagination = page.locator(PAGINATION_SELECTOR)
    current_text = pagination.inner_text().strip() if pagination.count() > 0 else ""
    print(f"✓ Tabel siap. Pagination awal: {repr(current_text)}")
    return current_text


def get_search_input(page: Page):
    """Ambil input search box."""
    search_input = page.get_by_label("Search")
    if search_input.count() == 0:
        search_input = page.locator("input[placeholder*='Search' i], input[aria-label*='Search' i]")

    if search_input.count() == 0:
        print("❌ Search input tidak ditemukan.")
        return None

    return search_input.first


def get_pagination(page: Page):
    """Ambil locator pagination."""
    pagination = page.locator(PAGINATION_SELECTOR)
    if pagination.count() == 0:
        print("❌ Pagination tidak ditemukan.")
        return None
    return pagination.first


def search_part_number(page: Page, part_number: str) -> int | None:
    """
    Mengisi search box dengan part_number, menunggu respon tabel,
    dan mengembalikan jumlah hasil (result_count int: 0, 1, >1).
    """
    search_input = get_search_input(page)
    if search_input is None:
        return None

    pagination = get_pagination(page)
    if pagination is None:
        return None

    # 1. Pastikan tabel tidak sedang dalam status loading '–' sebelum search
    old_pagination = pagination.inner_text().strip()
    if old_pagination in ["–", "-", ""]:
        old_pagination = wait_for_table_ready(page, timeout=8000)

    print("Pagination before search:", old_pagination)
    print("\nSearching:", part_number)

    # 2. Isi input pencarian (clear dulu lalu ketik)
    search_input.fill("")
    page.wait_for_timeout(200)
    search_input.fill(part_number)

    # Beri jeda debounce Vuetify
    page.wait_for_timeout(600)

    # 3. Tunggu hingga hasil search terupdate (baik pagination berubah atau loading selesai)
    try:
        page.wait_for_function(
            """
            (oldText) => {
                const pag = document.querySelector('.v-data-footer__pagination');
                const text = pag ? pag.innerText.trim() : '';

                // Cek jika pagination sudah berubah
                if (text !== '' && text !== oldText) return true;

                // Cek jika muncul 'No data available' di tabel
                const noData = document.querySelector('.v-data-table__empty-wrapper');
                if (noData && noData.offsetParent !== null) return true;

                return false;
            }
            """,
            arg=old_pagination,
            timeout=10000
        )
    except Exception:
        print("⚠ Tidak mendeteksi perubahan langsung, memeriksa status akhir tabel...")

    # Jeda singkat agar DOM stabil
    page.wait_for_timeout(500)

    # 4. Evaluasi Hasil Pencarian
    # Cek apakah ada notifikasi 'No data available' / data kosong
    empty_indicators = page.locator(
        ".v-data-table__empty-wrapper, "
        "tbody td:has-text('No data available'), "
        "tbody td:has-text('No matching records found'), "
        "tbody td:has-text('Tidak ada data')"
    )

    if empty_indicators.count() > 0 and empty_indicators.first.is_visible():
        print("\n========== SEARCH RESULT ==========")
        print("Status: 'No data available' terdeteksi.")
        print("Result count: 0")
        return 0

    new_pagination = pagination.inner_text().strip()
    print("\n========== SEARCH RESULT ==========")
    print("Pagination after search:", repr(new_pagination))

    # Jika pagination masih dash atau kosong setelah search
    if new_pagination in ["–", "-", ""]:
        rows = page.locator("tbody tr")
        # Jika hanya 1 row dan ada pesan kosong
        if rows.count() == 0 or (rows.count() == 1 and "no data" in rows.first.inner_text().lower()):
            print("Result count: 0")
            return 0

    # Parse format "1-10 of 1113" atau "1-1 of 1"
    try:
        if "of" in new_pagination.lower():
            total_str = new_pagination.lower().split("of")[-1].strip()
            # Hapus titik ribuan jika ada (misal 1.113 -> 1113)
            clean_str = total_str.replace(".", "").replace(",", "")
            result_count = int(clean_str)
            print("Result count:", result_count)
            return result_count
    except Exception as e:
        print(f"⚠ Gagal mem-parse text pagination '{new_pagination}': {e}")

    # Fallback: Hitung jumlah <tr> di dalam <tbody>
    tbody_rows = page.locator("tbody tr")
    row_count = tbody_rows.count()
    if row_count == 1 and "no data" in tbody_rows.first.inner_text().lower():
        result_count = 0
    else:
        result_count = row_count

    print("Result count (fallback from tbody rows):", result_count)
    return result_count
