from sqlalchemy import Column, Integer, String, Float, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import declarative_base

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
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    blockchain_tx_hash = Column(String, nullable=True)
