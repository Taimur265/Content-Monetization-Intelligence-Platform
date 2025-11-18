from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.sponsorship import DealStatus, PaymentStatus


class DeliverableCreate(BaseModel):
    title: str
    description: Optional[str] = None
    deliverable_type: str
    platform: str
    due_date: Optional[datetime] = None
    requirements: Optional[Dict[str, Any]] = None


class DeliverableResponse(DeliverableCreate):
    id: int
    deal_id: int
    completed_date: Optional[datetime] = None
    is_completed: bool
    content_url: Optional[str] = None
    content_id: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class PaymentCreate(BaseModel):
    amount: float
    currency: str = "USD"
    description: Optional[str] = None
    due_date: Optional[datetime] = None


class PaymentResponse(PaymentCreate):
    id: int
    deal_id: int
    status: PaymentStatus
    paid_date: Optional[datetime] = None
    invoice_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True


class DealBase(BaseModel):
    brand_name: str
    brand_contact_name: Optional[str] = None
    brand_contact_email: Optional[str] = None
    brand_contact_phone: Optional[str] = None
    deal_name: str
    description: Optional[str] = None
    deal_value: float
    currency: str = "USD"
    payment_terms: Optional[str] = None
    pitched_date: Optional[datetime] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    guaranteed_views: Optional[int] = None


class DealCreate(DealBase):
    status: DealStatus = DealStatus.PITCHED
    deliverables: Optional[List[DeliverableCreate]] = None
    payments: Optional[List[PaymentCreate]] = None


class DealUpdate(BaseModel):
    brand_name: Optional[str] = None
    brand_contact_name: Optional[str] = None
    brand_contact_email: Optional[str] = None
    deal_name: Optional[str] = None
    description: Optional[str] = None
    deal_value: Optional[float] = None
    currency: Optional[str] = None
    payment_terms: Optional[str] = None
    status: Optional[DealStatus] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    actual_views: Optional[int] = None
    engagement_rate: Optional[float] = None
    contract_signed: Optional[bool] = None


class DealResponse(DealBase):
    id: int
    user_id: int
    status: DealStatus
    confirmed_date: Optional[datetime] = None
    contract_file_path: Optional[str] = None
    contract_signed: bool
    actual_views: Optional[int] = None
    engagement_rate: Optional[float] = None
    deliverables: List[DeliverableResponse] = []
    payments: List[PaymentResponse] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
