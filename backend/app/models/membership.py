from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Membership(Base):
    __tablename__ = "memberships"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Platform details
    platform = Column(String, nullable=False)  # youtube, patreon, ko-fi
    platform_account_id = Column(String, nullable=True)

    # Overall stats
    total_active_members = Column(Integer, default=0)
    monthly_recurring_revenue = Column(Float, default=0.0)
    currency = Column(String, default="USD")
    average_lifetime_value = Column(Float, nullable=True)
    churn_rate = Column(Float, nullable=True)  # Percentage

    # API credentials
    api_credentials = Column(JSON, nullable=True)

    # Sync info
    last_synced = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="memberships")
    tiers = relationship("MembershipTier", back_populates="membership", cascade="all, delete-orphan")


class MembershipTier(Base):
    __tablename__ = "membership_tiers"

    id = Column(Integer, primary_key=True, index=True)
    membership_id = Column(Integer, ForeignKey("memberships.id"), nullable=False)

    # Tier details
    tier_name = Column(String, nullable=False)
    price = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    billing_period = Column(String, default="monthly")  # monthly, yearly

    # Stats
    active_members = Column(Integer, default=0)
    monthly_revenue = Column(Float, default=0.0)
    churn_rate = Column(Float, nullable=True)

    # Benefits
    benefits = Column(JSON, nullable=True)  # List of benefit descriptions
    benefit_utilization = Column(JSON, nullable=True)  # Usage stats per benefit

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    membership = relationship("Membership", back_populates="tiers")
