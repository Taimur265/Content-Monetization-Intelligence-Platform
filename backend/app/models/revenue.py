from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class RevenuePlatform(str, enum.Enum):
    YOUTUBE_ADSENSE = "youtube_adsense"
    TIKTOK_CREATOR_FUND = "tiktok_creator_fund"
    SPONSORSHIP = "sponsorship"
    AFFILIATE = "affiliate"
    MERCHANDISE = "merchandise"
    MEMBERSHIP = "membership"
    OTHER = "other"


class RevenueEntry(Base):
    __tablename__ = "revenue_entries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Revenue details
    platform = Column(Enum(RevenuePlatform), nullable=False)
    source_name = Column(String, nullable=True)  # Specific source (e.g., brand name, affiliate program)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    original_amount = Column(Float, nullable=True)  # Amount in original currency
    original_currency = Column(String, nullable=True)
    exchange_rate = Column(Float, nullable=True)

    # Timing
    date_earned = Column(DateTime, nullable=False)
    date_paid = Column(DateTime, nullable=True)

    # Content reference
    content_id = Column(String, nullable=True)  # Video ID or content reference
    content_title = Column(String, nullable=True)
    content_url = Column(String, nullable=True)

    # Additional data
    metadata = Column(JSON, nullable=True)  # Platform-specific data
    category_tags = Column(JSON, nullable=True)  # For tax categorization
    notes = Column(String, nullable=True)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="revenue_entries")
