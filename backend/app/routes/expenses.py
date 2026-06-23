from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.database import get_db
from app.models import User, Expense, ExpenseCategory
from app.schemas.expense import (
    ExpenseCreate, ExpenseResponse,
    ExpenseCategoryCreate, ExpenseCategoryResponse
)
from app.auth.jwt import get_current_user
from app.services.expenses import ExpensesService

router = APIRouter(prefix="/expenses", tags=["Expenses"])

@router.post("/categories", response_model=ExpenseCategoryResponse)
def create_expense_category(
    category_data: ExpenseCategoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    category = ExpenseCategory(
        **category_data.model_dump(),
        user_id=current_user.id
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    return category

@router.get("/categories", response_model=List[ExpenseCategoryResponse])
def get_expense_categories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return db.query(ExpenseCategory).filter(
        ExpenseCategory.user_id == current_user.id
    ).all()

@router.post("/", response_model=ExpenseResponse)
def create_expense(
    expense_data: ExpenseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return ExpensesService.create_expense(db, expense_data, current_user.id)

@router.get("/", response_model=List[ExpenseResponse])
def get_expenses(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100
):
    return ExpensesService.get_expenses(db, current_user.id, skip, limit)