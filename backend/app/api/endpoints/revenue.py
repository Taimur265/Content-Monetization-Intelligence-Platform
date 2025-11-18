from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import List, Optional
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.revenue import RevenueEntry, RevenuePlatform
from app.schemas.revenue import RevenueCreate, RevenueUpdate, RevenueResponse

router = APIRouter()


@router.get("/", response_model=List[RevenueResponse])
async def list_revenue_entries(
    platform: Optional[RevenuePlatform] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List revenue entries with filters"""
    query = db.query(RevenueEntry).filter(RevenueEntry.user_id == current_user.id)

    if platform:
        query = query.filter(RevenueEntry.platform == platform)
    if start_date:
        query = query.filter(RevenueEntry.date_earned >= start_date)
    if end_date:
        query = query.filter(RevenueEntry.date_earned <= end_date)

    return query.order_by(RevenueEntry.date_earned.desc()).offset(skip).limit(limit).all()


@router.post("/", response_model=RevenueResponse)
async def create_revenue_entry(
    revenue_in: RevenueCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new revenue entry"""
    revenue = RevenueEntry(
        user_id=current_user.id,
        **revenue_in.model_dump()
    )
    db.add(revenue)
    db.commit()
    db.refresh(revenue)
    return revenue


@router.get("/{revenue_id}", response_model=RevenueResponse)
async def get_revenue_entry(
    revenue_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific revenue entry"""
    revenue = db.query(RevenueEntry).filter(
        RevenueEntry.id == revenue_id,
        RevenueEntry.user_id == current_user.id
    ).first()

    if not revenue:
        raise HTTPException(status_code=404, detail="Revenue entry not found")

    return revenue


@router.put("/{revenue_id}", response_model=RevenueResponse)
async def update_revenue_entry(
    revenue_id: int,
    revenue_update: RevenueUpdate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update a revenue entry"""
    revenue = db.query(RevenueEntry).filter(
        RevenueEntry.id == revenue_id,
        RevenueEntry.user_id == current_user.id
    ).first()

    if not revenue:
        raise HTTPException(status_code=404, detail="Revenue entry not found")

    update_data = revenue_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(revenue, field, value)

    db.commit()
    db.refresh(revenue)
    return revenue


@router.delete("/{revenue_id}")
async def delete_revenue_entry(
    revenue_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete a revenue entry"""
    revenue = db.query(RevenueEntry).filter(
        RevenueEntry.id == revenue_id,
        RevenueEntry.user_id == current_user.id
    ).first()

    if not revenue:
        raise HTTPException(status_code=404, detail="Revenue entry not found")

    db.delete(revenue)
    db.commit()
    return {"message": "Revenue entry deleted"}


@router.get("/analytics/rpm-cpm")
async def get_rpm_cpm_analytics(
    period_days: int = Query(30),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get RPM and CPM analytics for ad revenue"""
    start_date = datetime.utcnow() - timedelta(days=period_days)

    # This would integrate with YouTube Analytics API for real data
    # For now, return placeholder structure
    return {
        "average_rpm": 0.0,
        "average_cpm": 0.0,
        "by_video": [],
        "trend": []
    }


@router.get("/analytics/geographic")
async def get_geographic_breakdown(
    period_days: int = Query(30),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get geographic revenue breakdown"""
    # This would integrate with platform APIs for real data
    return {
        "by_country": [],
        "top_countries": []
    }


@router.post("/sync/youtube")
async def sync_youtube_revenue(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Sync revenue data from YouTube AdSense"""
    if not current_user.youtube_credentials:
        raise HTTPException(status_code=400, detail="YouTube not connected")

    # TODO: Implement YouTube Analytics API integration
    return {"message": "YouTube sync initiated", "status": "pending"}


@router.post("/sync/tiktok")
async def sync_tiktok_revenue(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Sync revenue data from TikTok Creator Fund"""
    if not current_user.tiktok_credentials:
        raise HTTPException(status_code=400, detail="TikTok not connected")

    # TODO: Implement TikTok Business API integration
    return {"message": "TikTok sync initiated", "status": "pending"}
