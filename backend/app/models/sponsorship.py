from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, JSON, Text, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class DealStatus(str, enum.Enum):
    PITCHED = "pitched"
    NEGOTIATING = "negotiating"
    CONFIRMED = "confirmed"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class PaymentStatus(str, enum.Enum):
    PENDING = "pending"
    INVOICED = "invoiced"
    PAID = "paid"
    OVERDUE = "overdue"


class SponsorshipDeal(Base):
    __tablename__ = "sponsorship_deals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Brand information
    brand_name = Column(String, nullable=False, index=True)
    brand_contact_name = Column(String, nullable=True)
    brand_contact_email = Column(String, nullable=True)
    brand_contact_phone = Column(String, nullable=True)

    # Deal details
    deal_name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    deal_value = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    payment_terms = Column(String, nullable=True)  # e.g., "50% upfront, 50% on completion"

    # Status and timeline
    status = Column(Enum(DealStatus), default=DealStatus.PITCHED)
    pitched_date = Column(DateTime, nullable=True)
    confirmed_date = Column(DateTime, nullable=True)
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)

    # Contract
    contract_file_path = Column(String, nullable=True)
    contract_signed = Column(Boolean, default=False)

    # Performance metrics
    guaranteed_views = Column(Integer, nullable=True)
    actual_views = Column(Integer, nullable=True)
    engagement_rate = Column(Float, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="sponsorship_deals")
    deliverables = relationship("SponsorshipDeliverable", back_populates="deal", cascade="all, delete-orphan")
    payments = relationship("SponsorshipPayment", back_populates="deal", cascade="all, delete-orphan")


class SponsorshipDeliverable(Base):
    __tablename__ = "sponsorship_deliverables"

    id = Column(Integer, primary_key=True, index=True)
    deal_id = Column(Integer, ForeignKey("sponsorship_deals.id"), nullable=False)

    # Deliverable details
    title = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    deliverable_type = Column(String, nullable=False)  # video, post, story, etc.
    platform = Column(String, nullable=False)  # youtube, tiktok, instagram

    # Timeline
    due_date = Column(DateTime, nullable=True)
    completed_date = Column(DateTime, nullable=True)
    is_completed = Column(Boolean, default=False)

    # Content reference
    content_url = Column(String, nullable=True)
    content_id = Column(String, nullable=True)

    # Requirements
    requirements = Column(JSON, nullable=True)  # Talking points, must-includes, etc.

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    deal = relationship("SponsorshipDeal", back_populates="deliverables")


class SponsorshipPayment(Base):
    __tablename__ = "sponsorship_payments"

    id = Column(Integer, primary_key=True, index=True)
    deal_id = Column(Integer, ForeignKey("sponsorship_deals.id"), nullable=False)

    # Payment details
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    description = Column(String, nullable=True)  # e.g., "Initial payment", "Final payment"

    # Status
    status = Column(Enum(PaymentStatus), default=PaymentStatus.PENDING)
    due_date = Column(DateTime, nullable=True)
    paid_date = Column(DateTime, nullable=True)

    # Invoice reference
    invoice_id = Column(Integer, ForeignKey("invoices.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    deal = relationship("SponsorshipDeal", back_populates="payments")
