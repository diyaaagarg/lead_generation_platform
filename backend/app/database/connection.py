from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from dotenv import load_dotenv
import os

load_dotenv() #reads env file
DATABASE_URL = os.getenv("DATABASE_URL")   #gets postgresql://postgres:password@localhost:5432/lead_generation_db   
print(DATABASE_URL)   # Temporary
engine = create_engine(DATABASE_URL)  #bridge between FastAPI and PostgreSQL.
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)
Base = declarative_base()  #Every database model will inherit from this.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()