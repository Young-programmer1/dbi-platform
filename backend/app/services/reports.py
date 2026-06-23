from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Sale, SaleItem, Expense, Product, ExpenseCategory
from datetime import datetime, timedelta
from typing import Optional

class ReportsService:
    @staticmethod
    def generate_report(db: Session, user_id: int, period: str, 
                       start_date: Optional[datetime] = None, 
                       end_date: Optional[datetime] = None):
        
        if not start_date or not end_date:
            end_date = datetime.utcnow()
            if period == "daily":
                start_date = end_date - timedelta(days=1)
            elif period == "weekly":
                start_date = end_date - timedelta(weeks=1)
            elif period == "monthly":
                start_date = end_date - timedelta(days=30)
            elif period == "yearly":
                start_date = end_date - timedelta(days=365)
            else:
                start_date = end_date - timedelta(days=30)

        # Revenue
        revenue = db.query(func.coalesce(func.sum(Sale.total_amount), 0)).filter(
            Sale.user_id == user_id,
            Sale.sale_date.between(start_date, end_date)
        ).scalar()

        # Expenses
        expenses = db.query(func.coalesce(func.sum(Expense.amount), 0)).filter(
            Expense.user_id == user_id,
            Expense.expense_date.between(start_date, end_date)
        ).scalar()

        # Profit/Loss
        profit_loss = revenue - expenses

        # Total sales count
        total_sales_count = db.query(func.count(Sale.id)).filter(
            Sale.user_id == user_id,
            Sale.sale_date.between(start_date, end_date)
        ).scalar()

        # Best selling products
        best_selling = db.query(
            Product.name,
            func.sum(SaleItem.quantity).label('quantity_sold'),
            func.sum(SaleItem.total_price).label('revenue')
        ).join(
            SaleItem, SaleItem.product_id == Product.id
        ).join(
            Sale, Sale.id == SaleItem.sale_id
        ).filter(
            Product.user_id == user_id,
            Sale.sale_date.between(start_date, end_date)
        ).group_by(
            Product.id, Product.name
        ).order_by(
            func.sum(SaleItem.total_price).desc()
        ).limit(5).all()

        # Expense breakdown
        expense_breakdown = db.query(
            ExpenseCategory.name,
            func.sum(Expense.amount).label('amount')
        ).join(
            Expense, Expense.category_id == ExpenseCategory.id
        ).filter(
            Expense.user_id == user_id,
            Expense.expense_date.between(start_date, end_date)
        ).group_by(
            ExpenseCategory.id, ExpenseCategory.name
        ).all()

        total_expenses = sum(item[1] for item in expense_breakdown) or 1

        # Business insights
        insights = ReportsService.generate_insights(
            revenue, expenses, profit_loss, best_selling, expense_breakdown, total_expenses
        )

        return {
            "period": period,
            "start_date": start_date,
            "end_date": end_date,
            "revenue": float(revenue),
            "expenses": float(expenses),
            "profit_loss": float(profit_loss),
            "total_sales_count": total_sales_count,
            "best_selling_products": [
                {
                    "name": name,
                    "quantity_sold": int(qty or 0),
                    "revenue": float(rev or 0)
                } for name, qty, rev in best_selling
            ],
            "expense_breakdown": [
                {
                    "category": name,
                    "amount": float(amount or 0),
                    "percentage": round((amount / total_expenses) * 100, 2)
                } for name, amount in expense_breakdown
            ],
            "business_insights": insights
        }

    @staticmethod
    def generate_insights(revenue, expenses, profit_loss, best_selling, expense_breakdown, total_expenses):
        insights = []

        if profit_loss > 0:
            if best_selling:
                top_product = best_selling[0][0]
                insights.append({
                    "type": "positive",
                    "message": f"Your business is profitable with a net profit of ${profit_loss:,.2f}",
                    "recommendation": f"Consider scaling up production of {top_product} which is your best seller"
                })
        else:
            if expense_breakdown:
                highest_expense = max(expense_breakdown, key=lambda x: x[1])
                insights.append({
                    "type": "negative",
                    "message": f"Your business is running at a loss of ${abs(profit_loss):,.2f}",
                    "recommendation": f"Review and reduce spending in '{highest_expense[0]}' category (${highest_expense[1]:,.2f})"
                })

        # Slow moving inventory
        if best_selling and len(best_selling) > 1:
            insights.append({
                "type": "info",
                "message": "Product performance varies significantly",
                "recommendation": "Consider promoting slow-moving products or offering bundle deals"
            })

        # High expenses warning
        expense_ratio = (expenses / revenue * 100) if revenue > 0 else 0
        if expense_ratio > 80:
            insights.append({
                "type": "warning",
                "message": f"Your expense ratio is {expense_ratio:.1f}% of revenue",
                "recommendation": "High expenses relative to revenue. Look for cost-cutting opportunities"
            })

        return insights