import asyncio
from scraping.scraper.job_scraper import scrape_and_emit
async def run_scraper():
    signals = await scrape_and_emit()
    return signals

async def scheduled_scrape_loop():
    while True:
        await scrape_and_emit()
        await asyncio.sleep(3600)  # run every 1 hour
