from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import declarative_base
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
