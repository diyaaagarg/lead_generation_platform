from sqlalchemy import create_engine

urls_to_test = [
    "postgresql://postgres:Icanandiwill%4030@localhost:5433/lead_generation_db",
    "postgresql://postgres:Icanandiwill%4030@localhost:5432/lead_generation_db",
    "postgresql://postgres:postgres@localhost:5432/lead_generation_db"
]

for url in urls_to_test:
    print(f"Testing: {url}")
    try:
        engine = create_engine(url)
        with engine.connect() as conn:
            print(f"[SUCCESS] Connected to PostgreSQL at {url}!")
            break
    except Exception as e:
        print(f"Failed ({e})")
