from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional

class SaleItemCreate(BaseModel):
    product_id: int
    quantity: int

class SaleCreate(BaseModel):
    items: List[SaleItemCreate]
    notes: Optional[str] = None

class SaleItemResponse(BaseModel):
    id: int
    product_id: int
    product_name: str
    quantity: int
    unit_price: float
    total_price: float

    class Config:
        from_attributes = True

class SaleResponse(BaseModel):
    id: int
    user_id: int
    total_amount: float
    sale_date: datetime
    notes: Optional[str]
    items: List[SaleItemResponse]

    class Config:
        from_attributes = True