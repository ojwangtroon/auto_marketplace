import enum
import uuid
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, DateTime, Enum, JSON
from app.database import Base


class PartnerStatus(str, enum.Enum):
    PENDING_VERIFICATION = "PENDING_VERIFICATION"
    ACTIVE = "ACTIVE"
    SUSPENDED = "SUSPENDED"


# Vendor (Spare Parts Yard) Model
class VendorYard(Base):
    __tablename__ = "vendor_yards"

    id = Column(String, primary_key=True, default=lambda: f"YARD-{uuid.uuid4().hex[:8].upper()}")
    business_name = Column(String, nullable=False)
    phone_number = Column(String, unique=True, nullable=False)  # Used for WhatsApp Cloud API alerts
    mpesa_b2c_number = Column(String, nullable=False)  # For Escrow payouts
    location_zone = Column(String, nullable=False)  # e.g., "Nairobi Industrial Area"
    specialized_categories = Column(JSON, default=[])  # e.g., ["LIGHTING", "ENGINE"]

    # Trust Engine Metrics
    trust_score = Column(Float, default=100.0)
    response_rate_pct = Column(Float, default=100.0)
    defect_rate_pct = Column(Float, default=0.0)
    status = Column(Enum(PartnerStatus), default=PartnerStatus.PENDING_VERIFICATION)
    created_at = Column(DateTime, default=datetime.utcnow)


# Micro-Insurance Partner Model
class InsurancePartner(Base):
    __tablename__ = "insurance_partners"

    id = Column(String, primary_key=True, default=lambda: f"INS-{uuid.uuid4().hex[:8].upper()}")
    company_name = Column(String, nullable=False)
    api_endpoint = Column(String, nullable=False)
    api_key_hash = Column(String, nullable=False)
    git_rate_percentage = Column(Float, default=1.0)  # Premium percentage (e.g., 1.0%)
    status = Column(Enum(PartnerStatus), default=PartnerStatus.ACTIVE)
    created_at = Column(DateTime, default=datetime.utcnow)


# 3PL Logistics Partner / Courier Model
class LogisticsPartner(Base):
    __tablename__ = "logistics_partners"

    id = Column(String, primary_key=True, default=lambda: f"3PL-{uuid.uuid4().hex[:8].upper()}")
    carrier_name = Column(String, nullable=False)
    supported_fleet = Column(JSON, default=["BODA_RUNNER", "LIGHT_TRUCK"])  # Fleet types
    api_endpoint = Column(String, nullable=True)
    webhook_secret = Column(String, nullable=True)
    coverage_zones = Column(JSON, default=["Nairobi", "Mombasa"])
    status = Column(Enum(PartnerStatus), default=PartnerStatus.ACTIVE)
    created_at = Column(DateTime, default=datetime.utcnow)