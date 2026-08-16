from pydantic import BaseModel, HttpUrl, AnyHttpUrl
from typing import List, Dict, Optional, Any
from datetime import datetime

class AnalyzeRequest(BaseModel):
    url: str

class TopFactor(BaseModel):
    feature: str
    value: float

class AnalyzeResponse(BaseModel):
    url: str
    ml_verdict: str
    threat_intel_verdict: str
    combined_risk_score: float
    top_factors: List[TopFactor]
    cached: bool
    response_time_ms: float
    model_version: str

class ReportCreate(BaseModel):
    url: str
    report_type: str
    description: Optional[str] = None
    reporter_contact: Optional[str] = None

class ReportResponse(BaseModel):
    id: int
    url: str
    report_type: str
    description: Optional[str] = None
    reporter_contact: Optional[str] = None
    status: str
    created_at: datetime
    blockchain_tx_hash: Optional[str] = None

    class Config:
        from_attributes = True

class LoginRequest(BaseModel):
    email: str
    password: str

class InvestigatorResponse(BaseModel):
    id: int
    email: str
    created_at: datetime

    class Config:
        from_attributes = True

class SandboxRequest(BaseModel):
    url: str

class SandboxResultResponse(BaseModel):
    id: int
    url: str
    final_url: Optional[str]
    redirect_chain: str
    screenshot_path: Optional[str]
    page_title: Optional[str]
    page_text_excerpt: Optional[str]
    status: str
    visual_similarity_score: Optional[float]
    matched_brand: Optional[str]
    brand_impersonation_detected: bool = False
    related_report_id: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True

class CloakingRequest(BaseModel):
    url: AnyHttpUrl

class CloakingResultResponse(BaseModel):
    id: int
    url: str
    cloaking_detected: bool
    similarity_score: Optional[float]
    identity_results: str # JSON string
    difference_reason: Optional[str]
    related_report_id: Optional[int]
    created_at: datetime
    
    class Config:
        from_attributes = True
