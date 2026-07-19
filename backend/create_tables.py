from app.database.connection import engine
from app.models.business import Base

print("Creating tables...")

Base.metadata.create_all(bind=engine)

print("Tables created successfully.")