from sqlalchemy import create_engine, text
from BACKEND.plugin_api.config import config

engine = create_engine(config.DATABASE_URL)

def init_db():
    with engine.connect() as conn:
        conn.execute(text("""
        CREATE TABLE IF NOT EXISTS raw_signals (
            id SERIAL PRIMARY KEY,
            source TEXT,
            html TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """))
        conn.commit()

    print("Database tables created successfully.")

if __name__ == "__main__":
    init_db()
