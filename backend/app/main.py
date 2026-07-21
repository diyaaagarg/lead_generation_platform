from fastapi import FastAPI
from app.api.business_routes import router as business_router
from app.database.connection import engine, Base
# Import models so SQLAlchemy registers them
import app.models

Base.metadata.create_all(bind=engine)  #It tells SQLAlchemy:"Look at all registered models and create the corresponding tables in PostgreSQL if they don't already exist."
app = FastAPI(
    title="Lead Generation Platform",
    version="1.0.0"
)
app.include_router(business_router)
@app.get("/")
def home():
    return {
        "message": "Lead Generation Platform API is running!"
    }
