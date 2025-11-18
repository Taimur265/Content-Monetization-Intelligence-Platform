from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime
from typing import List, Optional
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.affiliate import AffiliateProgram, AffiliateLink
from app.schemas.affiliate import (
    AffiliateProgramCreate, AffiliateProgramResponse,
    AffiliateLinkCreate, AffiliateLinkResponse
)

router = APIRouter()


@router.get("/programs", response_model=List[AffiliateProgramResponse])
async def list_programs(
    network: Optional[str] = None,
    is_active: Optional[bool] = True,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List affiliate programs"""
    query = db.query(AffiliateProgram).filter(AffiliateProgram.user_id == current_user.id)

    if network:
        query = query.filter(AffiliateProgram.network_name.ilike(f"%{network}%"))
    if is_active is not None:
        query = query.filter(AffiliateProgram.is_active == is_active)

    return query.all()


@router.post("/programs", response_model=AffiliateProgramResponse)
async def create_program(
    program_in: AffiliateProgramCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Connect a new affiliate program"""
    program = AffiliateProgram(
        user_id=current_user.id,
        **program_in.model_dump()
    )
    db.add(program)
    db.commit()
    db.refresh(program)
    return program


@router.get("/programs/{program_id}", response_model=AffiliateProgramResponse)
async def get_program(
    program_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific program"""
    program = db.query(AffiliateProgram).filter(
        AffiliateProgram.id == program_id,
        AffiliateProgram.user_id == current_user.id
    ).first()

    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    return program


@router.post("/programs/{program_id}/sync")
async def sync_program_data(
    program_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Sync data from affiliate network"""
    program = db.query(AffiliateProgram).filter(
        AffiliateProgram.id == program_id,
        AffiliateProgram.user_id == current_user.id
    ).first()

    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    # TODO: Implement actual API sync based on network
    program.last_synced = datetime.utcnow()
    db.commit()

    return {"message": f"Sync initiated for {program.network_name}", "status": "pending"}


@router.get("/links", response_model=List[AffiliateLinkResponse])
async def list_links(
    program_id: Optional[int] = None,
    content_id: Optional[str] = None,
    is_active: Optional[bool] = True,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List affiliate links"""
    query = db.query(AffiliateLink).join(AffiliateProgram).filter(
        AffiliateProgram.user_id == current_user.id
    )

    if program_id:
        query = query.filter(AffiliateLink.program_id == program_id)
    if content_id:
        query = query.filter(AffiliateLink.content_id == content_id)
    if is_active is not None:
        query = query.filter(AffiliateLink.is_active == is_active)

    return query.all()


@router.post("/links", response_model=AffiliateLinkResponse)
async def create_link(
    link_in: AffiliateLinkCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a new affiliate tracking link"""
    # Verify program ownership
    program = db.query(AffiliateProgram).filter(
        AffiliateProgram.id == link_in.program_id,
        AffiliateProgram.user_id == current_user.id
    ).first()

    if not program:
        raise HTTPException(status_code=404, detail="Program not found")

    link = AffiliateLink(**link_in.model_dump())
    db.add(link)
    db.commit()
    db.refresh(link)
    return link


@router.get("/links/{link_id}/performance")
async def get_link_performance(
    link_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get performance metrics for a specific link"""
    link = db.query(AffiliateLink).join(AffiliateProgram).filter(
        AffiliateLink.id == link_id,
        AffiliateProgram.user_id == current_user.id
    ).first()

    if not link:
        raise HTTPException(status_code=404, detail="Link not found")

    conversion_rate = (link.conversion_count / link.click_count * 100) if link.click_count > 0 else 0

    return {
        "link_id": link.id,
        "clicks": link.click_count,
        "conversions": link.conversion_count,
        "conversion_rate": round(conversion_rate, 2),
        "commission_earned": link.commission_earned,
        "product_name": link.product_name
    }


@router.get("/summary")
async def get_affiliate_summary(
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get overall affiliate performance summary"""
    programs = db.query(AffiliateProgram).filter(
        AffiliateProgram.user_id == current_user.id,
        AffiliateProgram.is_active == True
    ).all()

    total_clicks = sum(p.total_clicks for p in programs)
    total_conversions = sum(p.total_conversions for p in programs)
    total_commission = sum(p.total_commission for p in programs)

    by_network = {}
    for p in programs:
        if p.network_name not in by_network:
            by_network[p.network_name] = 0
        by_network[p.network_name] += p.total_commission

    return {
        "total_programs": len(programs),
        "total_clicks": total_clicks,
        "total_conversions": total_conversions,
        "total_commission": round(total_commission, 2),
        "conversion_rate": round((total_conversions / total_clicks * 100) if total_clicks > 0 else 0, 2),
        "by_network": by_network
    }


@router.get("/products/ranking")
async def get_product_ranking(
    limit: int = Query(20),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get top performing affiliate products"""
    top_links = db.query(AffiliateLink).join(AffiliateProgram).filter(
        AffiliateProgram.user_id == current_user.id,
        AffiliateLink.product_name.isnot(None)
    ).order_by(AffiliateLink.commission_earned.desc()).limit(limit).all()

    return {
        "top_products": [
            {
                "product_name": link.product_name,
                "commission": link.commission_earned,
                "conversions": link.conversion_count,
                "clicks": link.click_count
            }
            for link in top_links
        ]
    }
