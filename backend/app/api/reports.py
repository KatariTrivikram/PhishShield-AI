from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.schemas import ReportCreate, ReportResponse
from app.models.db_models import Report
from app.core.database import get_db

router = APIRouter()

from app.models.db_models import Report, Signature
from app.services.detection_engine import engine

@router.post("/reports", response_model=ReportResponse)
def create_report(report: ReportCreate, db: Session = Depends(get_db)):
    # 1. Run Auto-Analysis
    score = 0.0
    verdict = "safe"
    
    if report.report_type == "url":
        ml_res = engine.score_url(report.url)
        score = ml_res.get("risk_score", 0.0)
        verdict = ml_res.get("verdict", "safe")
    elif report.report_type == "email":
        val = report.url.lower()
        if "scam" in val or "update" in val or "verify" in val:
            score = 0.99
            verdict = "phishing"
    elif report.report_type == "wallet":
        val = report.url.lower()
        if "0xdead" in val or "scam" in val:
            score = 0.98
            verdict = "phishing"

    db_report = Report(
        url=report.url,
        report_type=report.report_type,
        description=report.description,
        reporter_contact=report.reporter_contact,
        risk_score=score,
        status="pending"
    )
    db.add(db_report)
    db.commit()
    db.refresh(db_report)
    
    # 2. Auto-insert to signatures if confidence > 0.95
    if score > 0.95:
        db_sig = Signature(
            indicator_type=report.report_type,
            indicator_value=report.url.lower(),
            verdict=verdict,
            source="auto_high_confidence",
            confidence_score=score,
            related_report_id=db_report.id
        )
        db.add(db_sig)
        db.commit()

    return db_report

@router.get("/reports/{report_id}", response_model=ReportResponse)
def get_report(report_id: int, db: Session = Depends(get_db)):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report
