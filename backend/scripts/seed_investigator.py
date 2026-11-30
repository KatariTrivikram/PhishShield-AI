import os
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add the parent directory to sys.path so we can import the app
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.models.db_models import Investigator, Base
from app.core.security import get_password_hash

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./phishshield.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def seed_investigator():
    email = os.getenv("INVESTIGATOR_EMAIL")
    password = os.getenv("INVESTIGATOR_PASSWORD")
    
    if not email or not password:
        print("Error: INVESTIGATOR_EMAIL and INVESTIGATOR_PASSWORD environment variables must be set.")
        sys.exit(1)
        
    db = SessionLocal()
    try:
        existing = db.query(Investigator).filter(Investigator.email == email).first()
        if existing:
            print(f"Investigator account for {email} already exists.")
            return
            
        hashed_pw = get_password_hash(password)
        investigator = Investigator(email=email, hashed_password=hashed_pw)
        db.add(investigator)
        db.commit()
        print(f"Successfully seeded investigator account for {email}.")
    finally:
        db.close()

if __name__ == "__main__":
    seed_investigator()
