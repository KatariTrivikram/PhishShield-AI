from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import List, Optional
from app.core.database import get_db
from app.models.db_models import Investigator, Report, Signature
from app.models.schemas import ReportResponse
from app.core.deps import get_current_investigator
from app.services.blockchain import blockchain_service

router = APIRouter()

@router.get("/dashboard/stats")
def get_dashboard_stats(
    db: Session = Depends(get_db),
    current_investigator: Investigator = Depends(get_current_investigator)
):
    total_reports = db.query(func.count(Report.id)).scalar()
    pending_reports = db.query(func.count(Report.id)).filter(Report.status == "pending").scalar()
    verified_reports = db.query(func.count(Report.id)).filter(Report.status == "verified").scalar()
    rejected_reports = db.query(func.count(Report.id)).filter(Report.status == "rejected").scalar()
    
    total_signatures = db.query(func.count(Signature.id)).scalar()
    auto_signatures = db.query(func.count(Signature.id)).filter(Signature.source == "auto_high_confidence").scalar()
    investigator_signatures = db.query(func.count(Signature.id)).filter(Signature.source == "investigator_verified").scalar()

    return {
        "reports": {
            "total": total_reports,
            "pending": pending_reports,
            "verified": verified_reports,
            "rejected": rejected_reports
        },
        "signatures": {
            "total": total_signatures,
            "auto_high_confidence": auto_signatures,
            "investigator_verified": investigator_signatures
        }
    }

@router.get("/dashboard/reports", response_model=List[ReportResponse])
def get_reports(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    current_investigator: Investigator = Depends(get_current_investigator)
):
    query = db.query(Report)
    if status:
        query = query.filter(Report.status == status)
    # Order by newest first
    return query.order_by(Report.created_at.desc()).all()

@router.get("/dashboard/reports/{report_id}", response_model=ReportResponse)
def get_report_detail(
    report_id: int,
    db: Session = Depends(get_db),
    current_investigator: Investigator = Depends(get_current_investigator)
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report

@router.post("/dashboard/reports/{report_id}/approve")
def approve_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_investigator: Investigator = Depends(get_current_investigator)
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    
    if report.status == "verified":
        raise HTTPException(status_code=400, detail="Report already verified")
        
    report.status = "verified"
    
    # Check if a signature already exists to avoid duplicates
    existing_sig = db.query(Signature).filter(Signature.indicator_value == report.url).first()
    if not existing_sig:
        new_signature = Signature(
            indicator_type=report.report_type,
            indicator_value=report.url,
            verdict="malicious",
            source="investigator_verified",
            confidence_score=1.0,
            related_report_id=report.id
        )
        db.add(new_signature)
    else:
        existing_sig.source = "investigator_verified"
        existing_sig.confidence_score = 1.0
        existing_sig.related_report_id = report.id
        
    db.commit()
    
    # Submit to blockchain (fail-open)
    tx_hash = blockchain_service.submit_verification(report.url, "malicious")
    if tx_hash:
        report.blockchain_tx_hash = tx_hash
        db.commit()

    return {"message": "Report verified and signature added"}

@router.post("/dashboard/reports/{report_id}/reject")
def reject_report(
    report_id: int,
    db: Session = Depends(get_db),
    current_investigator: Investigator = Depends(get_current_investigator)
):
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
        
    report.status = "rejected"
    db.commit()
    return {"message": "Report rejected"}
