from pydantic import BaseModel
from typing import Optional, Dict, Any
from datetime import datetime


class AffiliateProgramBase(BaseModel):
    network_name: str
    program_name: str
    merchant_name: Optional[str] = None
    commission_type: str
    commission_rate: float
    cookie_duration_days: Optional[int] = None


class AffiliateProgramCreate(AffiliateProgramBase):
    api_credentials: Optional[Dict[str, Any]] = None


class AffiliateProgramResponse(AffiliateProgramBase):
    id: int
    user_id: int
    is_active: bool
    last_synced: Optional[datetime] = None
    total_clicks: int
    total_conversions: int
    total_commission: float
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AffiliateLinkBase(BaseModel):
    original_url: str
    affiliate_url: str
    short_url: Optional[str] = None
    product_name: Optional[str] = None
    product_sku: Optional[str] = None
    content_id: Optional[str] = None
    content_title: Optional[str] = None
    content_url: Optional[str] = None


class AffiliateLinkCreate(AffiliateLinkBase):
    program_id: int


class AffiliateLinkResponse(AffiliateLinkBase):
    id: int
    program_id: int
    click_count: int
    conversion_count: int
    commission_earned: float
    is_active: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
