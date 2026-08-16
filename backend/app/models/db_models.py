from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime, timezone

Base = declarative_base()

class Report(Base):
    __tablename__ = "reports"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, index=True)
    report_type = Column(String)  # url, email, qr, wallet
    description = Column(String, nullable=True)
    reporter_contact = Column(String, nullable=True)
    risk_score = Column(Float, nullable=True)
    status = Column(String, default="pending") # pending, verified, rejected
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    blockchain_tx_hash = Column(String, nullable=True)
    
    sandbox_results = relationship("SandboxResult", back_populates="report")
    cloaking_results = relationship("CloakingResult", back_populates="report")

class Signature(Base):
    __tablename__ = "signatures"

    id = Column(Integer, primary_key=True, index=True)
    indicator_type = Column(String, index=True) # url, email, wallet
    indicator_value = Column(String, index=True) # normalized value
    verdict = Column(String, default="malicious")
    source = Column(String) # auto_high_confidence, investigator_verified
    confidence_score = Column(Float)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    related_report_id = Column(Integer, nullable=True)

class Investigator(Base):
    __tablename__ = "investigators"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class SandboxResult(Base):
    __tablename__ = "sandbox_results"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, index=True)
    final_url = Column(String)
    redirect_chain = Column(String) # JSON string
    screenshot_path = Column(String, nullable=True)
    page_title = Column(String, nullable=True)
    page_text_excerpt = Column(String, nullable=True)
    status = Column(String) # 'success', 'timeout', 'unreachable', 'error'
    
    # Phase 8: Visual Similarity
    visual_similarity_score = Column(Float, nullable=True)
    matched_brand = Column(String, nullable=True)
    
    related_report_id = Column(Integer, ForeignKey("reports.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    report = relationship("Report", back_populates="sandbox_results")
    
    @property
    def brand_impersonation_detected(self) -> bool:
        """
        Returns True if a brand is visually matched but the domain is not in the legitimate_domains list.
        """
        if not self.matched_brand or not self.final_url:
            return False
            
        from app.services.visual_similarity import get_hashes_config
        from urllib.parse import urlparse
        
        config = get_hashes_config()
        brand_data = config.get(self.matched_brand, {})
        legitimate_domains = brand_data.get("legitimate_domains", [])
        
        parsed_url = urlparse(self.final_url)
        domain = parsed_url.netloc
        
        # Check if the exact domain or a subdomain matches
        for leg_domain in legitimate_domains:
            if domain == leg_domain or domain.endswith("." + leg_domain):
                return False
                
        return True

class CloakingResult(Base):
    __tablename__ = "cloaking_results"
    
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, index=True)
    cloaking_detected = Column(Boolean, default=False)
    similarity_score = Column(Float, nullable=True)
    identity_results = Column(String) # JSON string of the identity breakdown
    difference_reason = Column(String, nullable=True)
    
    related_report_id = Column(Integer, ForeignKey("reports.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    
    report = relationship("Report", back_populates="cloaking_results")
