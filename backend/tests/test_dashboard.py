import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
import sys

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.main import app
from app.core.database import get_db
from app.models.db_models import Base, Investigator, Report, Signature
from app.core.security import get_password_hash

# Setup Test DB
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_dashboard.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    
    # Seed investigator
    hashed_pw = get_password_hash("password123")
    inv = Investigator(email="admin@phishshield.ai", hashed_password=hashed_pw)
    db.add(inv)
    
    # Seed reports
    r1 = Report(url="http://malicious.com", report_type="url", status="pending")
    r2 = Report(url="http://safe.com", report_type="url", status="pending")
    db.add(r1)
    db.add(r2)
    
    db.commit()
    yield
    db.close()
    Base.metadata.drop_all(bind=engine)

def test_login_success():
    response = client.post("/api/v1/auth/login", json={"email": "admin@phishshield.ai", "password": "password123"})
    assert response.status_code == 200
    assert "access_token" in response.cookies

def test_login_failure():
    response = client.post("/api/v1/auth/login", json={"email": "admin@phishshield.ai", "password": "wrongpassword"})
    assert response.status_code == 401
    assert "access_token" not in response.cookies

def test_protected_route_without_jwt():
    client.cookies.clear()
    response = client.get("/api/v1/dashboard/stats")
    assert response.status_code == 401

def test_dashboard_stats_and_actions():
    # Login to get cookie
    login_resp = client.post("/api/v1/auth/login", json={"email": "admin@phishshield.ai", "password": "password123"})
    cookies = login_resp.cookies

    # Get stats
    stats_resp = client.get("/api/v1/dashboard/stats", cookies=cookies)
    assert stats_resp.status_code == 200
    assert stats_resp.json()["reports"]["total"] == 2
    assert stats_resp.json()["reports"]["pending"] == 2

    # Get reports
    reports_resp = client.get("/api/v1/dashboard/reports", cookies=cookies)
    assert reports_resp.status_code == 200
    reports = reports_resp.json()
    assert len(reports) == 2
    report_id_to_approve = reports[0]["id"]
    report_url = reports[0]["url"]

    # Approve report
    approve_resp = client.post(f"/api/v1/dashboard/reports/{report_id_to_approve}/approve", cookies=cookies)
    assert approve_resp.status_code == 200

    # Verify status changed
    updated_report_resp = client.get(f"/api/v1/dashboard/reports/{report_id_to_approve}", cookies=cookies)
    assert updated_report_resp.json()["status"] == "verified"

    # Verify signature added
    stats_resp2 = client.get("/api/v1/dashboard/stats", cookies=cookies)
    assert stats_resp2.json()["signatures"]["investigator_verified"] == 1
    assert stats_resp2.json()["reports"]["verified"] == 1
