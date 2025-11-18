from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Enum, JSON, Text
from sqlalchemy.orm import relationship
from datetime import datetime
import enum
from app.core.database import Base


class ExpenseCategory(str, enum.Enum):
    EQUIPMENT = "equipment"
    SOFTWARE = "software"
    CONTRACTORS = "contractors"
    TRAVEL = "travel"
    MARKETING = "marketing"
    OFFICE = "office"
    EDUCATION = "education"
    OTHER = "other"


class InvoiceStatus(str, enum.Enum):
    DRAFT = "draft"
    SENT = "sent"
    PAID = "paid"
    OVERDUE = "overdue"
    CANCELLED = "cancelled"


class ForecastType(str, enum.Enum):
    REVENUE = "revenue"
    EXPENSE = "expense"


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Expense details
    category = Column(Enum(ExpenseCategory), nullable=False)
    description = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")

    # Vendor info
    vendor_name = Column(String, nullable=True)

    # Dates
    expense_date = Column(DateTime, nullable=False)

    # Documentation
    receipt_path = Column(String, nullable=True)
    notes = Column(Text, nullable=True)

    # Tax
    is_tax_deductible = Column(Boolean, default=True)
    tax_category = Column(String, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="expenses")


class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Invoice number
    invoice_number = Column(String, unique=True, nullable=False)

    # Client/brand info
    client_name = Column(String, nullable=False)
    client_email = Column(String, nullable=True)
    client_address = Column(Text, nullable=True)

    # Amounts
    subtotal = Column(Float, nullable=False)
    tax_amount = Column(Float, default=0.0)
    total_amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")

    # Line items
    line_items = Column(JSON, nullable=False)  # List of {description, quantity, rate, amount}

    # Status and dates
    status = Column(Enum(InvoiceStatus), default=InvoiceStatus.DRAFT)
    issue_date = Column(DateTime, nullable=False)
    due_date = Column(DateTime, nullable=False)
    paid_date = Column(DateTime, nullable=True)

    # Notes
    notes = Column(Text, nullable=True)
    terms = Column(Text, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="invoices")


class Forecast(Base):
    __tablename__ = "forecasts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    # Forecast details
    forecast_type = Column(Enum(ForecastType), nullable=False)
    period_type = Column(String, nullable=False)  # month, quarter, year
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)

    # Predictions
    predicted_amount = Column(Float, nullable=False)
    confidence_level = Column(Float, nullable=True)  # 0.0 to 1.0
    model_used = Column(String, nullable=True)

    # Actual results (updated later)
    actual_amount = Column(Float, nullable=True)

    # Breakdown
    breakdown = Column(JSON, nullable=True)  # By category/source

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="forecasts")
