import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.core.database import get_db
from app.models.db_models import Base

# Setup test DB
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
Base.metadata.create_all(bind=engine)

# Use standard TestClient. In real world we'd use AsyncClient or test the lifespan.
client = TestClient(app)

# The lifespan context manager isn't run automatically by older versions of TestClient,
# but we can call it manually or just mock the detection engine if we just want to test API logic.
# For this phase test, we will assume `TestClient(app)` triggers startup, or we just test the routes.
# Actually TestClient explicitly triggers lifespan in modern FastAPI versions!

def test_analyze_urls():
    test_urls = [
        "https://google.com",                       
        "https://www.bankofamerica.com/login",      
        "http://paypal-update-account-verify.info", 
        "http://192.168.1.100/secure/login.php",    
        "https://g00gle.com/verify"                 
    ]
    
    with TestClient(app) as client:
        # The first request will take longer (uncached)
        first_url = test_urls[0]
        res1 = client.post("/api/v1/analyze", json={"url": first_url})
        assert res1.status_code == 200
        data1 = res1.json()
        assert data1["cached"] == False
        assert "combined_risk_score" in data1
        
        # Second request to the same URL should be cached
        res2 = client.post("/api/v1/analyze", json={"url": first_url})
        assert res2.status_code == 200
        data2 = res2.json()
        assert data2["cached"] == True
        
        # Test others
        for url in test_urls[1:]:
            res = client.post("/api/v1/analyze", json={"url": url})
            assert res.status_code == 200
            assert "ml_verdict" in res.json()

def test_reports_crud():
    with TestClient(app) as client:
        res = client.post("/api/v1/reports", json={
            "url": "http://bad-site.com",
            "report_type": "url",
            "description": "Looks phishy",
            "reporter_contact": "test@test.com"
        })
        assert res.status_code == 200
        report_data = res.json()
        assert report_data["id"] is not None
        assert report_data["status"] == "pending"
        
        report_id = report_data["id"]
        
        get_res = client.get(f"/api/v1/reports/{report_id}")
        assert get_res.status_code == 200
        assert get_res.json()["url"] == "http://bad-site.com"
