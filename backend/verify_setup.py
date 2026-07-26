from app.database.connection import engine, SessionLocal
import app.models as models

def verify():
    print("Verifying database schema...")
    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        biz_count = db.query(models.Business).count()
        camp_count = db.query(models.Campaign).count()
        log_count = db.query(models.ActivityLog).count()
        settings = db.query(models.UserSettings).first()
        
        print("=== VERIFICATION SUCCESSFUL ===")
        print(f"Database Engine: {engine}")
        print(f"Businesses count: {biz_count}")
        print(f"Campaigns count: {camp_count}")
        print(f"Activity logs count: {log_count}")
        print(f"Settings record exists: {settings is not None}")
    except Exception as e:
        print(f"Verification Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    verify()
