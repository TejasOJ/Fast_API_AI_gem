from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base
from dotenv import load_dotenv
import os

# ✅ Add these 3 lines
load_dotenv()

# ✅ Use .env OR fallback to SQLite
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./data/startup.db")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ✅ Move this to main.py (run once at startup)
# Base.metadata.create_all(bind=engine)
