from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.revenue import RevenuePlatform


class RevenueBase(BaseModel):
    platform: RevenuePlatform
    source_name: Optional[str] = None
    amount: float
    currency: str = "USD"
    original_amount: Optional[float] = None
    original_currency: Optional[str] = None
    exchange_rate: Optional[float] = None
    date_earned: datetime
    date_paid: Optional[datetime] = None
    content_id: Optional[str] = None
    content_title: Optional[str] = None
    content_url: Optional[str] = None
    metadata: Optional[Dict[str, Any]] = None
    category_tags: Optional[List[str]] = None
    notes: Optional[str] = None


class RevenueCreate(RevenueBase):
    pass


class RevenueUpdate(BaseModel):
    platform: Optional[RevenuePlatform] = None
    source_name: Optional[str] = None
    amount: Optional[float] = None
    currency: Optional[str] = None
    date_earned: Optional[datetime] = None
    date_paid: Optional[datetime] = None
    content_id: Optional[str] = None
    content_title: Optional[str] = None
    notes: Optional[str] = None
    category_tags: Optional[List[str]] = None


class RevenueResponse(RevenueBase):
    id: int
    user_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class RevenueSummary(BaseModel):
    total_revenue: float
    currency: str
    by_platform: Dict[str, float]
    by_month: Dict[str, float]
    top_content: List[Dict[str, Any]]
    period_comparison: Dict[str, Any]
