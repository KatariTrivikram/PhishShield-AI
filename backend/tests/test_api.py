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

def test_reports_crud_and_auto_analysis():
    with TestClient(app) as client:
        # 1. Submit high-confidence phishing report
        res = client.post("/api/v1/reports", json={
            "url": "http://paypal-update.com/login",
            "report_type": "url",
            "description": "Looks phishy",
            "reporter_contact": "test@test.com"
        })
        assert res.status_code == 200
        report_data = res.json()
        assert report_data["id"] is not None
        assert report_data["status"] == "pending"
        
        # Check that it auto-analyzed
        db = TestingSessionLocal()
        from app.models.db_models import Report, Signature
        report_row = db.query(Report).filter(Report.id == report_data["id"]).first()
        assert report_row.risk_score is not None
        assert report_row.risk_score > 0.95 # should trigger auto-insert
        
        # Check signature auto-insert
        sig = db.query(Signature).filter(Signature.related_report_id == report_row.id).first()
        assert sig is not None
        assert sig.indicator_type == "url"
        assert sig.indicator_value == "http://paypal-update.com/login"
        assert sig.source == "auto_high_confidence"
        
        db.close()

def test_analyze_signature_fast_path():
    with TestClient(app) as client:
        # Force a signature insert to test fast path
        db = TestingSessionLocal()
        from app.models.db_models import Signature
        db.add(Signature(indicator_type="url", indicator_value="http://fast-path-test.com", verdict="phishing", source="auto_high_confidence", confidence_score=0.99))
        db.commit()
        db.close()
        
        res = client.post("/api/v1/analyze", json={"url": "http://fast-path-test.com"})
        data = res.json()
        assert res.status_code == 200
        assert data["ml_verdict"] == "phishing"
        assert data["top_factors"][0]["feature"].startswith("signature match")
        
def test_lookup_endpoint():
    with TestClient(app) as client:
        # Test URL
        res_url = client.post("/api/v1/lookup", json={"indicator_type": "url", "value": "https://google.com"})
        assert res_url.status_code == 200
        
        # Test Email
        res_email = client.post("/api/v1/lookup", json={"indicator_type": "email", "value": "verify@scam.com"})
        assert res_email.status_code == 200
        assert res_email.json()["ml_verdict"] == "phishing"
        
        # Test Wallet
        res_wallet = client.post("/api/v1/lookup", json={"indicator_type": "wallet", "value": "0xdeadbeef"})
        assert res_wallet.status_code == 200
        assert res_wallet.json()["ml_verdict"] == "phishing"
