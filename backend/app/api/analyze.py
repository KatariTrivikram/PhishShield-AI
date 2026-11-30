import time
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.core.database import get_db
from app.models.db_models import Signature
from pydantic import BaseModel
from typing import List
from app.models.schemas import AnalyzeRequest, AnalyzeResponse, TopFactor
from app.services.detection_engine import engine
from app.services.threat_intel import check_threat_intel
from app.services.cache import get_cached_result, set_cached_result

router = APIRouter()

class LookupRequest(BaseModel):
    indicator_type: str # url, email, wallet
    value: str

@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_url(req: AnalyzeRequest, db: Session = Depends(get_db)):
    start_time = time.time()
    url = req.url
    
    # 1. Signature Check (Fast Path)
    sig = db.query(Signature).filter(
        Signature.indicator_type == "url",
        Signature.indicator_value == url.lower()
    ).first()
    
    if sig:
        return {
            "url": url,
            "ml_verdict": sig.verdict,
            "threat_intel_verdict": "safe", # Skip threat intel
            "combined_risk_score": sig.confidence_score,
            "top_factors": [{"feature": f"signature match ({sig.source})", "value": 1.0}],
            "cached": False,
            "response_time_ms": round((time.time() - start_time) * 1000, 2),
            "model_version": "1.0.0"
        }

    # 2. Check cache
    cached = get_cached_result(url)
    if cached:
        cached["cached"] = True
        cached["response_time_ms"] = round((time.time() - start_time) * 1000, 2)
        return cached

    # 3. Run ML Model
    ml_result = engine.score_url(url)
    
    # 4. Run Threat Intel concurrently
    intel_result = await check_threat_intel(url)
    
    # 5. Combine results
    ml_score = ml_result["risk_score"]
    ml_verdict = ml_result["verdict"]
    intel_verdict = intel_result["combined_intel_verdict"]
    
    final_score = ml_score
    if intel_verdict == "phishing" and ml_verdict != "phishing":
        final_score = max(ml_score, 0.8)

    response_data = {
        "url": url,
        "ml_verdict": ml_verdict,
        "threat_intel_verdict": intel_verdict,
        "combined_risk_score": final_score,
        "top_factors": ml_result["top_factors"],
        "cached": False,
        "response_time_ms": 0.0,
        "model_version": ml_result["model_version"]
    }
    
    set_cached_result(url, response_data.copy())
    response_data["response_time_ms"] = round((time.time() - start_time) * 1000, 2)
    return response_data

@router.post("/lookup", response_model=AnalyzeResponse)
async def lookup_indicator(req: LookupRequest, db: Session = Depends(get_db)):
    if req.indicator_type == "url":
        return await analyze_url(AnalyzeRequest(url=req.value), db)
    
    start_time = time.time()
    val = req.value.lower()
    
    sig = db.query(Signature).filter(
        Signature.indicator_type == req.indicator_type,
        Signature.indicator_value == val
    ).first()
    
    if sig:
        return {
            "url": req.value,
            "ml_verdict": sig.verdict,
            "threat_intel_verdict": "safe",
            "combined_risk_score": sig.confidence_score,
            "top_factors": [{"feature": f"signature match ({sig.source})", "value": 1.0}],
            "cached": False,
            "response_time_ms": round((time.time() - start_time) * 1000, 2),
            "model_version": "1.0.0"
        }
        
    # Heuristics if no signature
    score = 0.0
    verdict = "safe"
    if req.indicator_type == "email":
        if "scam" in val or "update" in val or "verify" in val:
            score = 0.99
            verdict = "phishing"
    elif req.indicator_type == "wallet":
        if "0xdead" in val or "scam" in val:
            score = 0.98
            verdict = "phishing"
            
    return {
        "url": req.value,
        "ml_verdict": verdict,
        "threat_intel_verdict": "safe",
        "combined_risk_score": score,
        "top_factors": [{"feature": "heuristic pattern match", "value": 1.0}] if score > 0 else [],
        "cached": False,
        "response_time_ms": round((time.time() - start_time) * 1000, 2),
        "model_version": "1.0.0"
    }
