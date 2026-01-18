from sqlalchemy import create_engine, text
from BACKEND.plugin_api.config import config
DATABASE_URL = config.DATABASE_URL


engine = create_engine(DATABASE_URL)

def store_raw_signal(source: str, html: str):
    with engine.begin() as conn:
        conn.execute(
            text("""
            CREATE TABLE IF NOT EXISTS raw_signals(
                id SERIAL PRIMARY KEY,
                source TEXT,
                html TEXT,
                created_at TIMESTAMP DEFAULT NOW()
            )
            """)
        )

        conn.execute(
            text("INSERT INTO raw_signals(source, html) VALUES(:s, :h)"),
            {"s": source, "h": html}
        )
