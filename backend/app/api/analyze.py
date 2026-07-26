import time
from fastapi import APIRouter
from app.models.schemas import AnalyzeRequest, AnalyzeResponse, TopFactor
from app.services.detection_engine import engine
from app.services.threat_intel import check_threat_intel
from app.services.cache import get_cached_result, set_cached_result

router = APIRouter()

@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_url(req: AnalyzeRequest):
    start_time = time.time()
    url = req.url
    
    # Check cache
    cached = get_cached_result(url)
    if cached:
        cached["cached"] = True
        cached["response_time_ms"] = round((time.time() - start_time) * 1000, 2)
        return cached

    # Run ML Model
    ml_result = engine.score_url(url)
    
    # Run Threat Intel concurrently
    intel_result = await check_threat_intel(url)
    
    # Combine results
    ml_score = ml_result["risk_score"]
    ml_verdict = ml_result["verdict"]
    intel_verdict = intel_result["combined_intel_verdict"]
    
    # Determine combined score/verdict
    # If ML says safe but intel says phishing, bump risk score and flag disagreement
    final_score = ml_score
    if intel_verdict == "phishing" and ml_verdict != "phishing":
        final_score = max(ml_score, 0.8)  # Boost score
    elif intel_verdict == "safe" and ml_verdict == "phishing":
        # Disagreement! Trust ML heavily but acknowledge intel
        pass

    response_data = {
        "url": url,
        "ml_verdict": ml_verdict,
        "threat_intel_verdict": intel_verdict,
        "combined_risk_score": final_score,
        "top_factors": ml_result["top_factors"],
        "cached": False,
        "response_time_ms": 0.0, # Updated below
        "model_version": ml_result["model_version"]
    }
    
    # Cache the result without response time
    set_cached_result(url, response_data.copy())
    
    response_data["response_time_ms"] = round((time.time() - start_time) * 1000, 2)
    return response_data
