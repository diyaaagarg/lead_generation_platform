from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.database.connection import engine, Base
import app.models # Register all SQLAlchemy models

# Create database tables automatically
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Automated Lead Generation & Outreach Platform",
    description="End-to-end B2B lead scraping, AI website analysis, personalized cold email generation, and campaign tracking.",
    version="1.0.0"
)

# Enable CORS for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import Routers
from app.api.business_routes import router as business_router
from app.api.email_routes import router as email_router
from app.api.send_email_routes import router as send_email_router
from app.api.scraper_routes import router as scraper_router
from app.api.campaign_routes import router as campaign_router
from app.api.settings_routes import router as settings_router
from app.api.dashboard_routes import router as dashboard_router

# Register API Routers under /api
app.include_router(business_router, prefix="/api")
app.include_router(email_router, prefix="/api")
app.include_router(send_email_router, prefix="/api")
app.include_router(scraper_router, prefix="/api")
app.include_router(campaign_router, prefix="/api")
app.include_router(settings_router, prefix="/api")
app.include_router(dashboard_router, prefix="/api")

@app.get("/health")
def health_check():
    return {"status": "online", "version": "1.0.0"}

# Serve Frontend static assets at root (index.html, styles.css, app.js)
frontend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../frontend"))
if os.path.exists(frontend_dir):
    app.mount("/", StaticFiles(directory=frontend_dir, html=True), name="frontend")
