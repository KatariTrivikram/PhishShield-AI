import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# We default to sqlite for local dev if DATABASE_URL is not set or if it's the example postgres URL without an actual DB
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./phishshield.db")

# SQLite needs check_same_thread=False
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    DATABASE_URL, connect_args=connect_args
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
