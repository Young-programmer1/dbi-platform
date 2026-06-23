from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class CategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None

class CategoryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class ProductCreate(BaseModel):
    name: str
    category_id: int
    cost_price: float
    selling_price: float
    stock_quantity: int = 0
    low_stock_threshold: int = 10
    description: Optional[str] = None

class ProductResponse(BaseModel):
    id: int
    name: str
    sku: str
    category_id: int
    cost_price: float
    selling_price: float
    stock_quantity: int
    low_stock_threshold: int
    description: Optional[str]
    user_id: int
    is_active: bool
    created_at: datetime
    category: Optional[CategoryResponse] = None

    class Config:
        from_attributes = True