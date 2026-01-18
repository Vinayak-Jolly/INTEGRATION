import asyncio
from scraping.scraper.scheduler import run_scraper


async def main():
    results = await run_scraper()

    print("\n========== SCRAPER TEST RESULTS ==========\n")
    print(f"Total signals returned: {len(results)}\n")

    for r in results[:10]:
        print(r)

asyncio.run(main())
