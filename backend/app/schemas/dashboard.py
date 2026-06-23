from pydantic import BaseModel
from typing import List, Optional

class LowStockProduct(BaseModel):
    id: int
    name: str
    sku: str
    stock_quantity: int
    low_stock_threshold: int

class TopSellingProduct(BaseModel):
    id: int
    name: str
    total_sold: int
    total_revenue: float

class DashboardResponse(BaseModel):
    total_revenue: float
    total_expenses: float
    net_profit: float
    total_sales_count: int
    low_stock_products: List[LowStockProduct]
    top_selling_products: List[TopSellingProduct]
    recent_sales: List
    recent_expenses: List