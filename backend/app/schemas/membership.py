from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class TierBase(BaseModel):
    tier_name: str
    price: float
    currency: str = "USD"
    billing_period: str = "monthly"
    benefits: Optional[List[str]] = None


class TierCreate(TierBase):
    pass


class TierResponse(TierBase):
    id: int
    membership_id: int
    active_members: int
    monthly_revenue: float
    churn_rate: Optional[float] = None
    benefit_utilization: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MembershipBase(BaseModel):
    platform: str
    platform_account_id: Optional[str] = None
    currency: str = "USD"


class MembershipCreate(MembershipBase):
    api_credentials: Optional[Dict[str, Any]] = None
    tiers: Optional[List[TierCreate]] = None


class MembershipResponse(MembershipBase):
    id: int
    user_id: int
    total_active_members: int
    monthly_recurring_revenue: float
    average_lifetime_value: Optional[float] = None
    churn_rate: Optional[float] = None
    last_synced: Optional[datetime] = None
    tiers: List[TierResponse] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
