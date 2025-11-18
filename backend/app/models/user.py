from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    is_superuser = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Platform connections
    youtube_credentials = Column(JSON, nullable=True)
    tiktok_credentials = Column(JSON, nullable=True)

    # Settings
    default_currency = Column(String, default="USD")
    timezone = Column(String, default="UTC")

    # Relationships
    revenue_entries = relationship("RevenueEntry", back_populates="user")
    sponsorship_deals = relationship("SponsorshipDeal", back_populates="user")
    affiliate_programs = relationship("AffiliateProgram", back_populates="user")
    merchandise_products = relationship("MerchandiseProduct", back_populates="user")
    memberships = relationship("Membership", back_populates="user")
    expenses = relationship("Expense", back_populates="user")
    invoices = relationship("Invoice", back_populates="user")
    forecasts = relationship("Forecast", back_populates="user")
