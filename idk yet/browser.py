from playwright.sync_api import sync_playwright, Page, BrowserContext, Playwright


def open_browser() -> tuple[Playwright, BrowserContext, Page]:
    """Launch persistent Chromium and return (p, context, page)."""

    p = sync_playwright().start()

    context = p.chromium.launch_persistent_context(
        user_data_dir="./browser-data",
        headless=False
    )

    page = context.pages[0] if context.pages else context.new_page()

    return p, context, page


def close_browser(p: Playwright, context: BrowserContext) -> None:
    """Keep browser open until user presses ENTER, then close cleanly."""
    input("\nPress ENTER to close the browser...")
    context.close()
    p.stop()
