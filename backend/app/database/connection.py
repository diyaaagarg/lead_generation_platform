from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
USE_SQLITE = os.getenv("USE_SQLITE", "true").lower() == "true"

engine = None

if not USE_SQLITE and DATABASE_URL and "postgresql" in DATABASE_URL:
    try:
        engine = create_engine(DATABASE_URL)
        with engine.connect() as conn:
            pass
        print(f"[Database] Connected to PostgreSQL: {DATABASE_URL}")
    except Exception as db_err:
        print(f"[Database Warning] PostgreSQL connection failed ({db_err}). Defaulting to SQLite.")
        engine = None

if engine is None:
    sqlite_url = "sqlite:///./lead_generation.db"
    engine = create_engine(sqlite_url, connect_args={"check_same_thread": False})
    print(f"[Database] Connected to SQLite database: {sqlite_url}")

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()