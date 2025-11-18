from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timedelta
from typing import Optional
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.revenue import RevenueEntry, RevenuePlatform
from app.models.sponsorship import SponsorshipDeal, DealStatus
from app.models.affiliate import AffiliateProgram
from app.models.membership import Membership

router = APIRouter()


@router.get("/summary")
async def get_dashboard_summary(
    period_days: int = Query(30, description="Number of days to include"),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get unified revenue summary for dashboard"""
    start_date = datetime.utcnow() - timedelta(days=period_days)
    prev_start_date = start_date - timedelta(days=period_days)

    # Current period revenue
    current_revenue = db.query(func.sum(RevenueEntry.amount)).filter(
        RevenueEntry.user_id == current_user.id,
        RevenueEntry.date_earned >= start_date
    ).scalar() or 0

    # Previous period revenue for comparison
    prev_revenue = db.query(func.sum(RevenueEntry.amount)).filter(
        RevenueEntry.user_id == current_user.id,
        RevenueEntry.date_earned >= prev_start_date,
        RevenueEntry.date_earned < start_date
    ).scalar() or 0

    # Revenue by platform
    platform_revenue = db.query(
        RevenueEntry.platform,
        func.sum(RevenueEntry.amount).label('total')
    ).filter(
        RevenueEntry.user_id == current_user.id,
        RevenueEntry.date_earned >= start_date
    ).group_by(RevenueEntry.platform).all()

    # Active sponsorship deals
    active_deals = db.query(func.count(SponsorshipDeal.id)).filter(
        SponsorshipDeal.user_id == current_user.id,
        SponsorshipDeal.status.in_([DealStatus.CONFIRMED, DealStatus.IN_PROGRESS])
    ).scalar() or 0

    # Calculate percentage change
    if prev_revenue > 0:
        change_percent = ((current_revenue - prev_revenue) / prev_revenue) * 100
    else:
        change_percent = 100 if current_revenue > 0 else 0

    return {
        "total_revenue": round(current_revenue, 2),
        "previous_period_revenue": round(prev_revenue, 2),
        "change_percent": round(change_percent, 2),
        "currency": current_user.default_currency,
        "period_days": period_days,
        "by_platform": {p.value: round(t, 2) for p, t in platform_revenue},
        "active_deals": active_deals
    }


@router.get("/revenue-breakdown")
async def get_revenue_breakdown(
    period_days: int = Query(30),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get detailed revenue breakdown by source"""
    start_date = datetime.utcnow() - timedelta(days=period_days)

    breakdown = db.query(
        RevenueEntry.platform,
        RevenueEntry.source_name,
        func.sum(RevenueEntry.amount).label('total'),
        func.count(RevenueEntry.id).label('count')
    ).filter(
        RevenueEntry.user_id == current_user.id,
        RevenueEntry.date_earned >= start_date
    ).group_by(
        RevenueEntry.platform,
        RevenueEntry.source_name
    ).all()

    return {
        "breakdown": [
            {
                "platform": r.platform.value,
                "source": r.source_name,
                "total": round(r.total, 2),
                "count": r.count
            }
            for r in breakdown
        ]
    }


@router.get("/trends")
async def get_revenue_trends(
    period_days: int = Query(90),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get revenue trends over time"""
    start_date = datetime.utcnow() - timedelta(days=period_days)

    # Daily revenue
    daily_revenue = db.query(
        func.date(RevenueEntry.date_earned).label('date'),
        func.sum(RevenueEntry.amount).label('total')
    ).filter(
        RevenueEntry.user_id == current_user.id,
        RevenueEntry.date_earned >= start_date
    ).group_by(
        func.date(RevenueEntry.date_earned)
    ).order_by('date').all()

    return {
        "daily": [
            {"date": str(d.date), "amount": round(d.total, 2)}
            for d in daily_revenue
        ]
    }


@router.get("/top-content")
async def get_top_content(
    limit: int = Query(10),
    period_days: int = Query(30),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get top earning content"""
    start_date = datetime.utcnow() - timedelta(days=period_days)

    top_content = db.query(
        RevenueEntry.content_id,
        RevenueEntry.content_title,
        func.sum(RevenueEntry.amount).label('total')
    ).filter(
        RevenueEntry.user_id == current_user.id,
        RevenueEntry.date_earned >= start_date,
        RevenueEntry.content_id.isnot(None)
    ).group_by(
        RevenueEntry.content_id,
        RevenueEntry.content_title
    ).order_by(func.sum(RevenueEntry.amount).desc()).limit(limit).all()

    return {
        "top_content": [
            {
                "content_id": c.content_id,
                "title": c.content_title,
                "revenue": round(c.total, 2)
            }
            for c in top_content
        ]
    }
