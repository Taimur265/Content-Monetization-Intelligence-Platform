from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from datetime import datetime, timedelta
from typing import List, Optional
from app.core.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.revenue import RevenueEntry
from app.models.financial import Expense, Invoice, Forecast, ExpenseCategory, InvoiceStatus, ForecastType
from app.schemas.financial import (
    ExpenseCreate, ExpenseResponse,
    InvoiceCreate, InvoiceResponse,
    ForecastCreate, ForecastResponse,
    ProfitLossReport, TaxSummary
)

router = APIRouter()


# Expenses
@router.get("/expenses", response_model=List[ExpenseResponse])
async def list_expenses(
    category: Optional[ExpenseCategory] = None,
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List expenses with filters"""
    query = db.query(Expense).filter(Expense.user_id == current_user.id)

    if category:
        query = query.filter(Expense.category == category)
    if start_date:
        query = query.filter(Expense.expense_date >= start_date)
    if end_date:
        query = query.filter(Expense.expense_date <= end_date)

    return query.order_by(Expense.expense_date.desc()).all()


@router.post("/expenses", response_model=ExpenseResponse)
async def create_expense(
    expense_in: ExpenseCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Add an expense"""
    expense = Expense(user_id=current_user.id, **expense_in.model_dump())
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@router.delete("/expenses/{expense_id}")
async def delete_expense(
    expense_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Delete an expense"""
    expense = db.query(Expense).filter(
        Expense.id == expense_id,
        Expense.user_id == current_user.id
    ).first()

    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")

    db.delete(expense)
    db.commit()
    return {"message": "Expense deleted"}


# Invoices
@router.get("/invoices", response_model=List[InvoiceResponse])
async def list_invoices(
    status: Optional[InvoiceStatus] = None,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """List invoices"""
    query = db.query(Invoice).filter(Invoice.user_id == current_user.id)

    if status:
        query = query.filter(Invoice.status == status)

    return query.order_by(Invoice.issue_date.desc()).all()


@router.post("/invoices", response_model=InvoiceResponse)
async def create_invoice(
    invoice_in: InvoiceCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create an invoice"""
    # Generate invoice number
    count = db.query(Invoice).filter(Invoice.user_id == current_user.id).count()
    invoice_number = f"INV-{datetime.utcnow().year}-{count + 1:04d}"

    invoice_data = invoice_in.model_dump()
    invoice_data['line_items'] = [item.model_dump() for item in invoice_in.line_items]

    invoice = Invoice(
        user_id=current_user.id,
        invoice_number=invoice_number,
        **invoice_data
    )
    db.add(invoice)
    db.commit()
    db.refresh(invoice)
    return invoice


@router.put("/invoices/{invoice_id}/status")
async def update_invoice_status(
    invoice_id: int,
    status: InvoiceStatus,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Update invoice status"""
    invoice = db.query(Invoice).filter(
        Invoice.id == invoice_id,
        Invoice.user_id == current_user.id
    ).first()

    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    invoice.status = status
    if status == InvoiceStatus.PAID:
        invoice.paid_date = datetime.utcnow()

    db.commit()
    return {"message": f"Invoice status updated to {status.value}"}


# Reports
@router.get("/profit-loss", response_model=ProfitLossReport)
async def get_profit_loss(
    start_date: datetime,
    end_date: datetime,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate profit and loss statement"""
    # Get revenue by source
    revenue_by_source = db.query(
        RevenueEntry.platform,
        func.sum(RevenueEntry.amount).label('total')
    ).filter(
        RevenueEntry.user_id == current_user.id,
        RevenueEntry.date_earned >= start_date,
        RevenueEntry.date_earned <= end_date
    ).group_by(RevenueEntry.platform).all()

    total_revenue = sum(r.total for r in revenue_by_source)

    # Get expenses by category
    expenses_by_category = db.query(
        Expense.category,
        func.sum(Expense.amount).label('total')
    ).filter(
        Expense.user_id == current_user.id,
        Expense.expense_date >= start_date,
        Expense.expense_date <= end_date
    ).group_by(Expense.category).all()

    total_expenses = sum(e.total for e in expenses_by_category)
    net_profit = total_revenue - total_expenses
    profit_margin = (net_profit / total_revenue * 100) if total_revenue > 0 else 0

    return ProfitLossReport(
        period_start=start_date,
        period_end=end_date,
        total_revenue=round(total_revenue, 2),
        revenue_by_source={r.platform.value: round(r.total, 2) for r in revenue_by_source},
        total_expenses=round(total_expenses, 2),
        expenses_by_category={e.category.value: round(e.total, 2) for e in expenses_by_category},
        net_profit=round(net_profit, 2),
        profit_margin=round(profit_margin, 2),
        currency=current_user.default_currency
    )


@router.get("/tax-summary", response_model=TaxSummary)
async def get_tax_summary(
    year: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get tax summary for a year"""
    start_date = datetime(year, 1, 1)
    end_date = datetime(year, 12, 31, 23, 59, 59)

    # Total income
    total_income = db.query(func.sum(RevenueEntry.amount)).filter(
        RevenueEntry.user_id == current_user.id,
        RevenueEntry.date_earned >= start_date,
        RevenueEntry.date_earned <= end_date
    ).scalar() or 0

    # Deductible expenses
    expenses_by_category = db.query(
        Expense.category,
        func.sum(Expense.amount).label('total')
    ).filter(
        Expense.user_id == current_user.id,
        Expense.expense_date >= start_date,
        Expense.expense_date <= end_date,
        Expense.is_tax_deductible == True
    ).group_by(Expense.category).all()

    deductible_expenses = sum(e.total for e in expenses_by_category)

    return TaxSummary(
        year=year,
        total_income=round(total_income, 2),
        deductible_expenses=round(deductible_expenses, 2),
        taxable_income=round(total_income - deductible_expenses, 2),
        expenses_by_category={e.category.value: round(e.total, 2) for e in expenses_by_category},
        currency=current_user.default_currency
    )


@router.get("/cash-flow")
async def get_cash_flow(
    period_months: int = Query(6),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Get cash flow projection"""
    monthly_data = []

    for i in range(period_months):
        month_start = datetime.utcnow().replace(day=1) - timedelta(days=30 * i)
        month_end = (month_start + timedelta(days=32)).replace(day=1) - timedelta(days=1)

        # Revenue
        revenue = db.query(func.sum(RevenueEntry.amount)).filter(
            RevenueEntry.user_id == current_user.id,
            RevenueEntry.date_earned >= month_start,
            RevenueEntry.date_earned <= month_end
        ).scalar() or 0

        # Expenses
        expenses = db.query(func.sum(Expense.amount)).filter(
            Expense.user_id == current_user.id,
            Expense.expense_date >= month_start,
            Expense.expense_date <= month_end
        ).scalar() or 0

        monthly_data.append({
            "month": month_start.strftime("%Y-%m"),
            "revenue": round(revenue, 2),
            "expenses": round(expenses, 2),
            "net_cash_flow": round(revenue - expenses, 2)
        })

    return {"monthly_cash_flow": list(reversed(monthly_data))}


# Forecasting
@router.post("/forecasts", response_model=ForecastResponse)
async def create_forecast(
    forecast_in: ForecastCreate,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Create a forecast"""
    forecast = Forecast(user_id=current_user.id, **forecast_in.model_dump())
    db.add(forecast)
    db.commit()
    db.refresh(forecast)
    return forecast


@router.get("/forecasts/generate")
async def generate_forecast(
    forecast_type: ForecastType,
    period_type: str = Query("month"),
    periods_ahead: int = Query(3),
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Generate revenue/expense forecast based on historical data"""
    # Get historical data (last 6 months)
    six_months_ago = datetime.utcnow() - timedelta(days=180)

    if forecast_type == ForecastType.REVENUE:
        historical = db.query(
            func.date_trunc('month', RevenueEntry.date_earned).label('month'),
            func.sum(RevenueEntry.amount).label('total')
        ).filter(
            RevenueEntry.user_id == current_user.id,
            RevenueEntry.date_earned >= six_months_ago
        ).group_by('month').order_by('month').all()
    else:
        historical = db.query(
            func.date_trunc('month', Expense.expense_date).label('month'),
            func.sum(Expense.amount).label('total')
        ).filter(
            Expense.user_id == current_user.id,
            Expense.expense_date >= six_months_ago
        ).group_by('month').order_by('month').all()

    if not historical:
        return {"forecasts": [], "message": "Insufficient historical data"}

    # Simple moving average forecast
    amounts = [h.total for h in historical]
    avg = sum(amounts) / len(amounts) if amounts else 0

    # Calculate trend
    if len(amounts) >= 2:
        trend = (amounts[-1] - amounts[0]) / len(amounts)
    else:
        trend = 0

    forecasts = []
    for i in range(1, periods_ahead + 1):
        predicted = avg + (trend * i)
        forecasts.append({
            "period": i,
            "predicted_amount": round(max(0, predicted), 2),
            "confidence": 0.7 - (i * 0.1)  # Decreasing confidence
        })

    return {
        "forecast_type": forecast_type.value,
        "historical_average": round(avg, 2),
        "trend": round(trend, 2),
        "forecasts": forecasts
    }


@router.get("/export/csv")
async def export_transactions_csv(
    start_date: datetime,
    end_date: datetime,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
):
    """Export transactions as CSV data"""
    # Get revenue
    revenue = db.query(RevenueEntry).filter(
        RevenueEntry.user_id == current_user.id,
        RevenueEntry.date_earned >= start_date,
        RevenueEntry.date_earned <= end_date
    ).all()

    # Get expenses
    expenses = db.query(Expense).filter(
        Expense.user_id == current_user.id,
        Expense.expense_date >= start_date,
        Expense.expense_date <= end_date
    ).all()

    transactions = []

    for r in revenue:
        transactions.append({
            "date": r.date_earned.isoformat(),
            "type": "revenue",
            "category": r.platform.value,
            "description": r.source_name or r.content_title or "",
            "amount": r.amount,
            "currency": r.currency
        })

    for e in expenses:
        transactions.append({
            "date": e.expense_date.isoformat(),
            "type": "expense",
            "category": e.category.value,
            "description": e.description,
            "amount": -e.amount,
            "currency": e.currency
        })

    return {
        "transactions": sorted(transactions, key=lambda x: x['date']),
        "total_count": len(transactions)
    }
