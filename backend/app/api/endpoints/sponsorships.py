from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Optional
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.sponsorship import SponsorshipDeal, SponsorshipDeliverable, SponsorshipPayment, DealStatus, PaymentStatus
from app.schemas.sponsorship import (
    DealCreate, DealUpdate, DealResponse,
    DeliverableCreate, DeliverableResponse,
    PaymentCreate, PaymentResponse
)

router = APIRouter()


@router.get("/", response_model=List[DealResponse])
async def list_deals(
    status: Optional[DealStatus] = None,
    brand_name: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List sponsorship deals with filters"""
    query = db.query(SponsorshipDeal).filter(SponsorshipDeal.user_id == current_user.id)

    if status:
        query = query.filter(SponsorshipDeal.status == status)
    if brand_name:
        query = query.filter(SponsorshipDeal.brand_name.ilike(f"%{brand_name}%"))

    return query.order_by(SponsorshipDeal.created_at.desc()).offset(skip).limit(limit).all()


@router.post("/", response_model=DealResponse)
async def create_deal(
    deal_in: DealCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new sponsorship deal"""
    deal_data = deal_in.model_dump(exclude={'deliverables', 'payments'})
    deal = SponsorshipDeal(user_id=current_user.id, **deal_data)

    # Add deliverables
    if deal_in.deliverables:
        for deliv_data in deal_in.deliverables:
            deliverable = SponsorshipDeliverable(**deliv_data.model_dump())
            deal.deliverables.append(deliverable)

    # Add payments
    if deal_in.payments:
        for payment_data in deal_in.payments:
            payment = SponsorshipPayment(**payment_data.model_dump())
            deal.payments.append(payment)

    db.add(deal)
    db.commit()
    db.refresh(deal)
    return deal


@router.get("/{deal_id}", response_model=DealResponse)
async def get_deal(
    deal_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific deal"""
    deal = db.query(SponsorshipDeal).filter(
        SponsorshipDeal.id == deal_id,
        SponsorshipDeal.user_id == current_user.id
    ).first()

    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")

    return deal


@router.put("/{deal_id}", response_model=DealResponse)
async def update_deal(
    deal_id: int,
    deal_update: DealUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a deal"""
    deal = db.query(SponsorshipDeal).filter(
        SponsorshipDeal.id == deal_id,
        SponsorshipDeal.user_id == current_user.id
    ).first()

    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")

    update_data = deal_update.model_dump(exclude_unset=True)

    # Handle status change
    if 'status' in update_data:
        if update_data['status'] == DealStatus.CONFIRMED and not deal.confirmed_date:
            deal.confirmed_date = datetime.utcnow()

    for field, value in update_data.items():
        setattr(deal, field, value)

    db.commit()
    db.refresh(deal)
    return deal


@router.delete("/{deal_id}")
async def delete_deal(
    deal_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a deal"""
    deal = db.query(SponsorshipDeal).filter(
        SponsorshipDeal.id == deal_id,
        SponsorshipDeal.user_id == current_user.id
    ).first()

    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")

    db.delete(deal)
    db.commit()
    return {"message": "Deal deleted"}


@router.post("/{deal_id}/deliverables", response_model=DeliverableResponse)
async def add_deliverable(
    deal_id: int,
    deliverable_in: DeliverableCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add a deliverable to a deal"""
    deal = db.query(SponsorshipDeal).filter(
        SponsorshipDeal.id == deal_id,
        SponsorshipDeal.user_id == current_user.id
    ).first()

    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")

    deliverable = SponsorshipDeliverable(
        deal_id=deal_id,
        **deliverable_in.model_dump()
    )
    db.add(deliverable)
    db.commit()
    db.refresh(deliverable)
    return deliverable


@router.put("/deliverables/{deliverable_id}/complete")
async def mark_deliverable_complete(
    deliverable_id: int,
    content_url: Optional[str] = None,
    content_id: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Mark a deliverable as completed"""
    deliverable = db.query(SponsorshipDeliverable).join(SponsorshipDeal).filter(
        SponsorshipDeliverable.id == deliverable_id,
        SponsorshipDeal.user_id == current_user.id
    ).first()

    if not deliverable:
        raise HTTPException(status_code=404, detail="Deliverable not found")

    deliverable.is_completed = True
    deliverable.completed_date = datetime.utcnow()
    if content_url:
        deliverable.content_url = content_url
    if content_id:
        deliverable.content_id = content_id

    db.commit()
    return {"message": "Deliverable marked as complete"}


@router.post("/{deal_id}/payments", response_model=PaymentResponse)
async def add_payment(
    deal_id: int,
    payment_in: PaymentCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add a payment milestone to a deal"""
    deal = db.query(SponsorshipDeal).filter(
        SponsorshipDeal.id == deal_id,
        SponsorshipDeal.user_id == current_user.id
    ).first()

    if not deal:
        raise HTTPException(status_code=404, detail="Deal not found")

    payment = SponsorshipPayment(
        deal_id=deal_id,
        **payment_in.model_dump()
    )
    db.add(payment)
    db.commit()
    db.refresh(payment)
    return payment


@router.put("/payments/{payment_id}/received")
async def record_payment_received(
    payment_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Record that a payment has been received"""
    payment = db.query(SponsorshipPayment).join(SponsorshipDeal).filter(
        SponsorshipPayment.id == payment_id,
        SponsorshipDeal.user_id == current_user.id
    ).first()

    if not payment:
        raise HTTPException(status_code=404, detail="Payment not found")

    payment.status = PaymentStatus.PAID
    payment.paid_date = datetime.utcnow()
    db.commit()

    return {"message": "Payment recorded as received"}


@router.get("/brand/{brand_name}/history")
async def get_brand_history(
    brand_name: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get history of deals with a specific brand"""
    deals = db.query(SponsorshipDeal).filter(
        SponsorshipDeal.user_id == current_user.id,
        SponsorshipDeal.brand_name.ilike(f"%{brand_name}%")
    ).order_by(SponsorshipDeal.created_at.desc()).all()

    total_value = sum(d.deal_value for d in deals)
    completed_deals = [d for d in deals if d.status == DealStatus.COMPLETED]

    return {
        "brand_name": brand_name,
        "total_deals": len(deals),
        "completed_deals": len(completed_deals),
        "total_value": total_value,
        "deals": [DealResponse.model_validate(d) for d in deals]
    }


@router.get("/calculate-rate")
async def calculate_suggested_rate(
    platform: str,
    content_type: str,
    followers: int,
    avg_views: int,
    engagement_rate: float,
    current_user: User = Depends(get_current_active_user)
):
    """Calculate suggested sponsorship rate based on metrics"""
    # Base rate calculation (simplified)
    base_rate = avg_views * 0.02  # $0.02 per view base

    # Engagement multiplier
    if engagement_rate > 5:
        engagement_mult = 1.5
    elif engagement_rate > 3:
        engagement_mult = 1.2
    else:
        engagement_mult = 1.0

    # Platform multiplier
    platform_mult = {
        "youtube": 1.0,
        "tiktok": 0.8,
        "instagram": 1.2
    }.get(platform.lower(), 1.0)

    # Content type multiplier
    content_mult = {
        "dedicated": 1.5,
        "integration": 1.0,
        "mention": 0.5
    }.get(content_type.lower(), 1.0)

    suggested_rate = base_rate * engagement_mult * platform_mult * content_mult

    return {
        "suggested_rate": round(suggested_rate, 2),
        "rate_range": {
            "low": round(suggested_rate * 0.8, 2),
            "high": round(suggested_rate * 1.3, 2)
        },
        "factors": {
            "base_rate": round(base_rate, 2),
            "engagement_multiplier": engagement_mult,
            "platform_multiplier": platform_mult,
            "content_multiplier": content_mult
        }
    }
