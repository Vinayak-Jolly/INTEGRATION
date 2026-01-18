from playwright.async_api import async_playwright

from scraping.scraper.compliance import is_domain_allowed
from scraping.scraper.robots_checker import is_path_allowed
from scraping.storage.raw_store import store_raw_signal

TARGET_URLS = [
    # -------- Greenhouse (boards.greenhouse.io/<company>) --------
    "https://boards.greenhouse.io/airbnb",
    "https://boards.greenhouse.io/stripe",
    "https://boards.greenhouse.io/coinbase",
    "https://boards.greenhouse.io/dropbox",
    "https://boards.greenhouse.io/robinhood",
    "https://boards.greenhouse.io/doordash",
    "https://boards.greenhouse.io/square",
    "https://boards.greenhouse.io/lyft",
    "https://boards.greenhouse.io/pinterest",
    "https://boards.greenhouse.io/reddit",

    # -------- Lever (jobs.lever.co/<company>) --------
    "https://jobs.lever.co/figma",
    "https://jobs.lever.co/ramp",
    "https://jobs.lever.co/robinhood",
    "https://jobs.lever.co/coinbase",
    "https://jobs.lever.co/zipline",
    "https://jobs.lever.co/postmates",
    "https://jobs.lever.co/rover",
    "https://jobs.lever.co/handshake",
    "https://jobs.lever.co/angellist",
    "https://jobs.lever.co/honey",
]


async def scrape_and_emit():
    signals = []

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

            # 5. Return plain signal
            signals.append({
                "source": url,
                "snippet": html[:1500]
            })

        await browser.close()

    return signals
