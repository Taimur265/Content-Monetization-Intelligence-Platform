from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class AffiliateProgram(Base):
    __tablename__ = "affiliate_programs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Program details
    network_name = Column(String, nullable=False)  # Amazon, Impact, ShareASale, etc.
    program_name = Column(String, nullable=False)
    merchant_name = Column(String, nullable=True)

    # Commission structure
    commission_type = Column(String, nullable=False)  # percentage, flat
    commission_rate = Column(Float, nullable=False)  # Rate or flat amount
    cookie_duration_days = Column(Integer, nullable=True)

    # API credentials (encrypted)
    api_credentials = Column(JSON, nullable=True)

    # Status
    is_active = Column(Boolean, default=True)
    last_synced = Column(DateTime, nullable=True)

    # Stats
    total_clicks = Column(Integer, default=0)
    total_conversions = Column(Integer, default=0)
    total_commission = Column(Float, default=0.0)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="affiliate_programs")
    links = relationship("AffiliateLink", back_populates="program", cascade="all, delete-orphan")


class AffiliateLink(Base):
    __tablename__ = "affiliate_links"

    id = Column(Integer, primary_key=True, index=True)
    program_id = Column(Integer, ForeignKey("affiliate_programs.id"), nullable=False)

    # Link details
    original_url = Column(String, nullable=False)
    affiliate_url = Column(String, nullable=False)
    short_url = Column(String, nullable=True)
    product_name = Column(String, nullable=True)
    product_sku = Column(String, nullable=True)

    # Content association
    content_id = Column(String, nullable=True)
    content_title = Column(String, nullable=True)
    content_url = Column(String, nullable=True)

    # Performance
    click_count = Column(Integer, default=0)
    conversion_count = Column(Integer, default=0)
    commission_earned = Column(Float, default=0.0)

    # Status
    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    program = relationship("AffiliateProgram", back_populates="links")
