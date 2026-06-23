from pydantic import BaseModel
from datetime import datetime
from typing import Optional

class ExpenseCategoryCreate(BaseModel):
    name: str
    description: Optional[str] = None

class ExpenseCategoryResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    user_id: int
    created_at: datetime

    class Config:
        from_attributes = True

class ExpenseCreate(BaseModel):
    category_id: int
    amount: float
    description: str
    expense_date: Optional[datetime] = None

class ExpenseResponse(BaseModel):
    id: int
    user_id: int
    category_id: int
    amount: float
    description: str
    expense_date: datetime
    category: Optional[ExpenseCategoryResponse] = None

    class Config:
        from_attributes = True