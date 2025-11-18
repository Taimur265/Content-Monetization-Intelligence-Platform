from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.financial import ExpenseCategory, InvoiceStatus, ForecastType


class ExpenseBase(BaseModel):
    category: ExpenseCategory
    description: str
    amount: float
    currency: str = "USD"
    vendor_name: Optional[str] = None
    expense_date: datetime
    notes: Optional[str] = None
    is_tax_deductible: bool = True
    tax_category: Optional[str] = None


class ExpenseCreate(ExpenseBase):
    pass


class ExpenseResponse(ExpenseBase):
    id: int
    user_id: int
    receipt_path: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class LineItem(BaseModel):
    description: str
    quantity: int
    rate: float
    amount: float


class InvoiceBase(BaseModel):
    client_name: str
    client_email: Optional[str] = None
    client_address: Optional[str] = None
    subtotal: float
    tax_amount: float = 0.0
    total_amount: float
    currency: str = "USD"
    line_items: List[LineItem]
    issue_date: datetime
    due_date: datetime
    notes: Optional[str] = None
    terms: Optional[str] = None


class InvoiceCreate(InvoiceBase):
    pass


class InvoiceResponse(InvoiceBase):
    id: int
    user_id: int
    invoice_number: str
    status: InvoiceStatus
    paid_date: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ForecastBase(BaseModel):
    forecast_type: ForecastType
    period_type: str
    period_start: datetime
    period_end: datetime
    predicted_amount: float
    confidence_level: Optional[float] = None
    model_used: Optional[str] = None
    breakdown: Optional[Dict[str, Any]] = None


class ForecastCreate(ForecastBase):
    pass


class ForecastResponse(ForecastBase):
    id: int
    user_id: int
    actual_amount: Optional[float] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ProfitLossReport(BaseModel):
    period_start: datetime
    period_end: datetime
    total_revenue: float
    revenue_by_source: Dict[str, float]
    total_expenses: float
    expenses_by_category: Dict[str, float]
    net_profit: float
    profit_margin: float
    currency: str


class TaxSummary(BaseModel):
    year: int
    total_income: float
    deductible_expenses: float
    taxable_income: float
    expenses_by_category: Dict[str, float]
    currency: str
