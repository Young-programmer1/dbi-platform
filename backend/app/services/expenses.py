from sqlalchemy.orm import Session
from app.models import Expense
from app.schemas.expense import ExpenseCreate

class ExpensesService:
    @staticmethod
    def create_expense(db: Session, expense_data: ExpenseCreate, user_id: int):
        expense = Expense(
            user_id=user_id,
            **expense_data.model_dump()
        )
        db.add(expense)
        db.commit()
        db.refresh(expense)
        return expense

    @staticmethod
    def get_expenses(db: Session, user_id: int, skip: int = 0, limit: int = 100):
        return db.query(Expense).filter(
            Expense.user_id == user_id
        ).order_by(Expense.expense_date.desc()).offset(skip).limit(limit).all()