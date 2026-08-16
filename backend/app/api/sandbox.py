from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
import json
from app.core.database import get_db
from app.models.db_models import SandboxResult, Report, CloakingResult
from app.models.schemas import SandboxRequest, SandboxResultResponse, CloakingRequest, CloakingResultResponse
from app.services.sandbox import detonate_url

router = APIRouter()

@router.post("/sandbox/detonate", response_model=SandboxResultResponse)
def api_detonate_url(
    request: SandboxRequest,
    db: Session = Depends(get_db)
):
    # Synchronously call the detonation service (can be slow, 15s timeout)
    result = detonate_url(request.url)
    
    # Store in DB
    db_result = SandboxResult(
        url=request.url,
        final_url=result["final_url"],
        redirect_chain=json.dumps(result["redirect_chain"]),
        screenshot_path=result["screenshot_path"],
        page_title=result["page_title"],
        page_text_excerpt=result["page_text_excerpt"],
        status=result["status"]
    )
    
    if result["status"] == "success" and result["screenshot_path"]:
        try:
            from app.services.visual_similarity import compare_screenshot
            sim_result = compare_screenshot(result["screenshot_path"])
            db_result.matched_brand = sim_result["matched_brand"]
            db_result.visual_similarity_score = sim_result["similarity_score"]
        except Exception as e:
            pass
    
    db.add(db_result)
    db.commit()
    db.refresh(db_result)
    
    return db_result

@router.get("/sandbox/results/{result_id}", response_model=SandboxResultResponse)
def get_sandbox_result(
    result_id: int,
    db: Session = Depends(get_db)
):
    result = db.query(SandboxResult).filter(SandboxResult.id == result_id).first()
    if not result:
        raise HTTPException(status_code=404, detail="Sandbox result not found")
        
    return result

@router.post("/sandbox/detect-cloaking", response_model=CloakingResultResponse)
def detect_cloaking(request: CloakingRequest, db: Session = Depends(get_db)):
    url = str(request.url)
    
    from app.services.cloaking_detector import detect_cloaking as run_detect_cloaking
    
    result = run_detect_cloaking(url)
    
    db_result = CloakingResult(
        url=url,
        cloaking_detected=result["cloaking_detected"],
        similarity_score=result["similarity_score"],
        identity_results=json.dumps(result["identity_results"]),
        difference_reason=result["difference_reason"]
    )
    
    db.add(db_result)
    db.commit()
    db.refresh(db_result)
    
    return db_result
