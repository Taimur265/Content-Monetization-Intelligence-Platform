from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import List, Optional
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.membership import Membership, MembershipTier
from app.schemas.membership import MembershipCreate, MembershipResponse, TierCreate, TierResponse

router = APIRouter()


@router.get("/", response_model=List[MembershipResponse])
async def list_memberships(
    platform: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List membership platforms"""
    query = db.query(Membership).filter(Membership.user_id == current_user.id)

    if platform:
        query = query.filter(Membership.platform == platform)

    return query.all()


@router.post("/", response_model=MembershipResponse)
async def create_membership(
    membership_in: MembershipCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Connect a membership platform"""
    membership_data = membership_in.model_dump(exclude={'tiers'})
    membership = Membership(user_id=current_user.id, **membership_data)

    # Add tiers
    if membership_in.tiers:
        for tier_data in membership_in.tiers:
            tier = MembershipTier(**tier_data.model_dump())
            membership.tiers.append(tier)

    db.add(membership)
    db.commit()
    db.refresh(membership)
    return membership


@router.get("/{membership_id}", response_model=MembershipResponse)
async def get_membership(
    membership_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific membership"""
    membership = db.query(Membership).filter(
        Membership.id == membership_id,
        Membership.user_id == current_user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")

    return membership


@router.post("/{membership_id}/tiers", response_model=TierResponse)
async def add_tier(
    membership_id: int,
    tier_in: TierCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add a tier to a membership"""
    membership = db.query(Membership).filter(
        Membership.id == membership_id,
        Membership.user_id == current_user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")

    tier = MembershipTier(
        membership_id=membership_id,
        **tier_in.model_dump()
    )
    db.add(tier)
    db.commit()
    db.refresh(tier)
    return tier


@router.get("/{membership_id}/analytics")
async def get_tier_analytics(
    membership_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get analytics for membership tiers"""
    membership = db.query(Membership).filter(
        Membership.id == membership_id,
        Membership.user_id == current_user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")

    tier_analytics = []
    for tier in membership.tiers:
        tier_analytics.append({
            "tier_name": tier.tier_name,
            "price": tier.price,
            "active_members": tier.active_members,
            "monthly_revenue": tier.monthly_revenue,
            "churn_rate": tier.churn_rate,
            "percentage_of_total": round(
                (tier.active_members / membership.total_active_members * 100)
                if membership.total_active_members > 0 else 0, 2
            )
        })

    return {
        "membership_id": membership.id,
        "platform": membership.platform,
        "total_mrr": membership.monthly_recurring_revenue,
        "total_members": membership.total_active_members,
        "average_ltv": membership.average_lifetime_value,
        "overall_churn": membership.churn_rate,
        "tiers": tier_analytics
    }


@router.get("/{membership_id}/churn")
async def get_churn_analysis(
    membership_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get churn analysis for a membership"""
    membership = db.query(Membership).filter(
        Membership.id == membership_id,
        Membership.user_id == current_user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")

    # Calculate churn by tier
    tier_churn = []
    for tier in membership.tiers:
        tier_churn.append({
            "tier_name": tier.tier_name,
            "churn_rate": tier.churn_rate or 0,
            "members_at_risk": int((tier.churn_rate or 0) / 100 * tier.active_members)
        })

    return {
        "overall_churn_rate": membership.churn_rate or 0,
        "by_tier": tier_churn,
        "estimated_monthly_loss": round(
            (membership.churn_rate or 0) / 100 * membership.monthly_recurring_revenue, 2
        )
    }


@router.get("/{membership_id}/ltv")
async def get_lifetime_value(
    membership_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get member lifetime value analysis"""
    membership = db.query(Membership).filter(
        Membership.id == membership_id,
        Membership.user_id == current_user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")

    # Simple LTV calculation: ARPU / Churn Rate
    arpu = membership.monthly_recurring_revenue / membership.total_active_members if membership.total_active_members > 0 else 0
    churn = membership.churn_rate or 5  # Default 5% if not set
    ltv = (arpu / (churn / 100)) if churn > 0 else arpu * 12

    return {
        "average_revenue_per_user": round(arpu, 2),
        "churn_rate": churn,
        "estimated_ltv": round(ltv, 2),
        "current_ltv": membership.average_lifetime_value
    }


@router.post("/{membership_id}/sync")
async def sync_membership_data(
    membership_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Sync membership data from platform"""
    membership = db.query(Membership).filter(
        Membership.id == membership_id,
        Membership.user_id == current_user.id
    ).first()

    if not membership:
        raise HTTPException(status_code=404, detail="Membership not found")

    # TODO: Implement YouTube Memberships, Patreon, Ko-fi API integrations
    membership.last_synced = datetime.utcnow()
    db.commit()

    return {"message": f"Sync initiated for {membership.platform}", "status": "pending"}
