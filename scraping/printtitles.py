from sqlalchemy import create_engine, text
from bs4 import BeautifulSoup

DB_URL = "postgresql://postgres:frai@localhost:5432/outbound_plugin"

engine = create_engine(DB_URL)

def extract_greenhouse_titles(html: str):
    soup = BeautifulSoup(html, "lxml")
    titles = []

    # Greenhouse job links usually have /jobs/<id>
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if "/jobs/" in href:
            title = a.get_text(strip=True)
            if title and len(title) > 2:
                titles.append(title)

    # remove duplicates while keeping order
    seen = set()
    unique = []
    for t in titles:
        if t not in seen:
            unique.append(t)
            seen.add(t)
    return unique


def main():
    with engine.connect() as conn:
        rows = conn.execute(
            text("""
                SELECT id, source, html
                FROM raw_signals
                WHERE source LIKE 'https://boards.greenhouse.io/%'
                ORDER BY id DESC
                LIMIT 5
            """)
        ).fetchall()

    all_titles = []
    for row in rows:
        titles = extract_greenhouse_titles(row.html)
        all_titles.extend(titles)

    # unique across all pages
    seen = set()
    final = []
    for t in all_titles:
        if t not in seen:
            final.append(t)
            seen.add(t)

    print("\n===== 20 JOB TITLES (GREENHOUSE) =====\n")
    for i, t in enumerate(final[:20], start=1):
        print(f"{i}. {t}")


if __name__ == "__main__":
    main()
