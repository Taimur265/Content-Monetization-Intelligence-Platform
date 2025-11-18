from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ProductBase(BaseModel):
    store_platform: str
    store_product_id: Optional[str] = None
    product_name: str
    sku: Optional[str] = None
    description: Optional[str] = None
    product_type: Optional[str] = None
    cost_price: Optional[float] = None
    sale_price: float
    currency: str = "USD"
    current_inventory: Optional[int] = None
    low_stock_threshold: int = 10


class ProductCreate(ProductBase):
    video_mentions: Optional[List[str]] = None


class ProductResponse(ProductBase):
    id: int
    user_id: int
    profit_margin: Optional[float] = None
    total_units_sold: int
    total_revenue: float
    video_mentions: Optional[List[str]] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class SaleBase(BaseModel):
    quantity: int
    unit_price: float
    total_amount: float
    currency: str = "USD"
    customer_country: Optional[str] = None
    customer_region: Optional[str] = None
    order_id: Optional[str] = None
    order_date: datetime


class SaleCreate(SaleBase):
    product_id: int


class SaleResponse(SaleBase):
    id: int
    product_id: int
    created_at: datetime

    class Config:
        from_attributes = True
