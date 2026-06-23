from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class ExpenseBreakdown(BaseModel):
    category: str
    amount: float
    percentage: float

class BestSellingProduct(BaseModel):
    name: str
    quantity_sold: int
    revenue: float

class BusinessInsight(BaseModel):
    type: str  # 'positive', 'negative', 'warning', 'info'
    message: str
    recommendation: str

class ReportResponse(BaseModel):
    period: str
    start_date: datetime
    end_date: datetime
    revenue: float
    expenses: float
    profit_loss: float
    best_selling_products: List[BestSellingProduct]
    expense_breakdown: List[ExpenseBreakdown]
    business_insights: List[BusinessInsight]
    total_sales_count: int