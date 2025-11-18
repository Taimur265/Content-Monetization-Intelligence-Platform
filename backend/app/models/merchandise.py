from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class MerchandiseProduct(Base):
    __tablename__ = "merchandise_products"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Store platform
    store_platform = Column(String, nullable=False)  # Shopify, Spring, etc.
    store_product_id = Column(String, nullable=True)

    # Product details
    product_name = Column(String, nullable=False)
    sku = Column(String, nullable=True)
    description = Column(String, nullable=True)
    product_type = Column(String, nullable=True)  # shirt, hoodie, mug, etc.

    # Pricing
    cost_price = Column(Float, nullable=True)
    sale_price = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    profit_margin = Column(Float, nullable=True)

    # Inventory
    current_inventory = Column(Integer, nullable=True)
    low_stock_threshold = Column(Integer, default=10)

    # Stats
    total_units_sold = Column(Integer, default=0)
    total_revenue = Column(Float, default=0.0)

    # Video mentions
    video_mentions = Column(JSON, nullable=True)  # List of content IDs

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="merchandise_products")
    sales = relationship("MerchandiseSale", back_populates="product", cascade="all, delete-orphan")


class MerchandiseSale(Base):
    __tablename__ = "merchandise_sales"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("merchandise_products.id"), nullable=False)

    # Sale details
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Float, nullable=False)
    total_amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")

    # Customer info
    customer_country = Column(String, nullable=True)
    customer_region = Column(String, nullable=True)

    # Order reference
    order_id = Column(String, nullable=True)
    order_date = Column(DateTime, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    product = relationship("MerchandiseProduct", back_populates="sales")
