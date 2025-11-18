from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import datetime, timedelta
from typing import List, Optional
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.merchandise import MerchandiseProduct, MerchandiseSale
from app.schemas.merchandise import ProductCreate, ProductResponse, SaleCreate, SaleResponse

router = APIRouter()


@router.get("/products", response_model=List[ProductResponse])
async def list_products(
    store_platform: Optional[str] = None,
    product_type: Optional[str] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List merchandise products"""
    query = db.query(MerchandiseProduct).filter(MerchandiseProduct.user_id == current_user.id)

    if store_platform:
        query = query.filter(MerchandiseProduct.store_platform == store_platform)
    if product_type:
        query = query.filter(MerchandiseProduct.product_type == product_type)

    return query.all()


@router.post("/products", response_model=ProductResponse)
async def create_product(
    product_in: ProductCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add a merchandise product"""
    product_data = product_in.model_dump()

    # Calculate profit margin
    if product_in.cost_price and product_in.sale_price:
        margin = ((product_in.sale_price - product_in.cost_price) / product_in.sale_price) * 100
        product_data['profit_margin'] = round(margin, 2)

    product = MerchandiseProduct(user_id=current_user.id, **product_data)
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("/products/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get a specific product"""
    product = db.query(MerchandiseProduct).filter(
        MerchandiseProduct.id == product_id,
        MerchandiseProduct.user_id == current_user.id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    return product


@router.post("/sales", response_model=SaleResponse)
async def record_sale(
    sale_in: SaleCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Record a merchandise sale"""
    # Verify product ownership
    product = db.query(MerchandiseProduct).filter(
        MerchandiseProduct.id == sale_in.product_id,
        MerchandiseProduct.user_id == current_user.id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    sale = MerchandiseSale(**sale_in.model_dump())
    db.add(sale)

    # Update product stats
    product.total_units_sold += sale_in.quantity
    product.total_revenue += sale_in.total_amount
    if product.current_inventory:
        product.current_inventory -= sale_in.quantity

    db.commit()
    db.refresh(sale)
    return sale


@router.get("/products/{product_id}/performance")
async def get_product_performance(
    product_id: int,
    period_days: int = Query(30),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get performance metrics for a product"""
    product = db.query(MerchandiseProduct).filter(
        MerchandiseProduct.id == product_id,
        MerchandiseProduct.user_id == current_user.id
    ).first()

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    start_date = datetime.utcnow() - timedelta(days=period_days)

    # Get sales data
    sales_data = db.query(
        func.sum(MerchandiseSale.quantity).label('units'),
        func.sum(MerchandiseSale.total_amount).label('revenue')
    ).filter(
        MerchandiseSale.product_id == product_id,
        MerchandiseSale.order_date >= start_date
    ).first()

    return {
        "product_id": product.id,
        "product_name": product.product_name,
        "period_days": period_days,
        "units_sold": sales_data.units or 0,
        "revenue": round(sales_data.revenue or 0, 2),
        "profit_margin": product.profit_margin,
        "current_inventory": product.current_inventory,
        "low_stock": product.current_inventory and product.current_inventory <= product.low_stock_threshold
    }


@router.get("/analytics/profit")
async def get_profit_analysis(
    period_days: int = Query(30),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get merchandise profit analysis"""
    start_date = datetime.utcnow() - timedelta(days=period_days)

    products = db.query(MerchandiseProduct).filter(
        MerchandiseProduct.user_id == current_user.id
    ).all()

    total_revenue = 0
    total_cost = 0
    by_product = []

    for product in products:
        sales = db.query(
            func.sum(MerchandiseSale.quantity).label('units'),
            func.sum(MerchandiseSale.total_amount).label('revenue')
        ).filter(
            MerchandiseSale.product_id == product.id,
            MerchandiseSale.order_date >= start_date
        ).first()

        if sales.revenue:
            revenue = sales.revenue
            cost = (product.cost_price or 0) * (sales.units or 0)
            profit = revenue - cost

            total_revenue += revenue
            total_cost += cost

            by_product.append({
                "product_name": product.product_name,
                "revenue": round(revenue, 2),
                "cost": round(cost, 2),
                "profit": round(profit, 2),
                "units": sales.units
            })

    return {
        "total_revenue": round(total_revenue, 2),
        "total_cost": round(total_cost, 2),
        "total_profit": round(total_revenue - total_cost, 2),
        "profit_margin": round(((total_revenue - total_cost) / total_revenue * 100) if total_revenue > 0 else 0, 2),
        "by_product": sorted(by_product, key=lambda x: x['profit'], reverse=True)
    }


@router.get("/analytics/geographic")
async def get_geographic_sales(
    period_days: int = Query(30),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get geographic distribution of sales"""
    start_date = datetime.utcnow() - timedelta(days=period_days)

    by_country = db.query(
        MerchandiseSale.customer_country,
        func.sum(MerchandiseSale.total_amount).label('revenue'),
        func.sum(MerchandiseSale.quantity).label('units')
    ).join(MerchandiseProduct).filter(
        MerchandiseProduct.user_id == current_user.id,
        MerchandiseSale.order_date >= start_date,
        MerchandiseSale.customer_country.isnot(None)
    ).group_by(MerchandiseSale.customer_country).all()

    return {
        "by_country": [
            {
                "country": c.customer_country,
                "revenue": round(c.revenue, 2),
                "units": c.units
            }
            for c in by_country
        ]
    }


@router.post("/sync/{platform}")
async def sync_store_data(
    platform: str,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Sync merchandise data from store platform"""
    # TODO: Implement Shopify, Spring, etc. integrations
    return {"message": f"Sync initiated for {platform}", "status": "pending"}
