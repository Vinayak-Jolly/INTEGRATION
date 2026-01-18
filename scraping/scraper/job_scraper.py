from playwright.async_api import async_playwright
from scraper.compliance import is_domain_allowed
from scraper.robots_checker import is_path_allowed
from storage.raw_store import store_raw_signal

from plugin_api.frai_models import FraiEvent
from events.frai_event_types import INTENT_SIGNAL

TARGET_URLS = [
    "https://boards.greenhouse.io/example",
    "https://jobs.lever.co/example"
]

async def scrape_and_emit():

    events = []

    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()

        for url in TARGET_URLS:

            # 1. Domain allowlist check
            if not is_domain_allowed(url):
                print(f"[BLOCKED] Domain not in allowlist: {url}")
                continue

            # 2. Robots.txt compliance check
            if not is_path_allowed(url):
                print(f"[BLOCKED] Robots.txt disallows: {url}")
                continue

            # 3. Safe to scrape
            print(f"[SCRAPING] {url}")
            await page.goto(url, timeout=60000)
            html = await page.content()

            # 4. Store raw data
            store_raw_signal(url, html)

            # 5. Emit Frai intent event
            events.append(
                FraiEvent(
                    event_type=INTENT_SIGNAL,
                    payload={
                        "source": url,
                        "snippet": html[:1500]
                    }
                )
            )

        await browser.close()

    return events
