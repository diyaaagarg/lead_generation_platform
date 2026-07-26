from app.database.connection import engine, Base
import app.models

print("Creating database tables for all models...")

Base.metadata.create_all(bind=engine)

print("All database tables created successfully.")