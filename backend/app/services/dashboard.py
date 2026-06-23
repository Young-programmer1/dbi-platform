from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Sale, Expense, Product
from datetime import datetime, timedelta

class DashboardService:
    @staticmethod
    def get_dashboard_data(db: Session, user_id: int):
        # Total revenue (last 30 days)
        thirty_days_ago = datetime.utcnow() - timedelta(days=30)
        
        total_revenue = db.query(func.coalesce(func.sum(Sale.total_amount), 0)).filter(
            Sale.user_id == user_id,
            Sale.sale_date >= thirty_days_ago
        ).scalar()

        # Total expenses (last 30 days)
        total_expenses = db.query(func.coalesce(func.sum(Expense.amount), 0)).filter(
            Expense.user_id == user_id,
            Expense.expense_date >= thirty_days_ago
        ).scalar()

        # Net profit
        net_profit = total_revenue - total_expenses

        # Total sales count
        total_sales_count = db.query(func.count(Sale.id)).filter(
            Sale.user_id == user_id,
            Sale.sale_date >= thirty_days_ago
        ).scalar()

        # Low stock products
        low_stock_products = db.query(Product).filter(
            Product.user_id == user_id,
            Product.is_active == True,
            Product.stock_quantity <= Product.low_stock_threshold
        ).all()

        # Top selling products
        top_products = db.query(
            Product.name,
            func.sum(SaleItem.quantity).label('total_sold'),
            func.sum(SaleItem.total_price).label('total_revenue')
        ).join(
            SaleItem, SaleItem.product_id == Product.id
        ).filter(
            Product.user_id == user_id
        ).group_by(
            Product.id, Product.name
        ).order_by(
            func.sum(SaleItem.total_price).desc()
        ).limit(5).all()

        # Recent sales
        recent_sales = db.query(Sale).filter(
            Sale.user_id == user_id
        ).order_by(Sale.sale_date.desc()).limit(10).all()

        # Recent expenses
        recent_expenses = db.query(Expense).filter(
            Expense.user_id == user_id
        ).order_by(Expense.expense_date.desc()).limit(10).all()

        return {
            "total_revenue": float(total_revenue),
            "total_expenses": float(total_expenses),
            "net_profit": float(net_profit),
            "total_sales_count": total_sales_count,
            "low_stock_products": [
                {
                    "id": p.id,
                    "name": p.name,
                    "sku": p.sku,
                    "stock_quantity": p.stock_quantity,
                    "low_stock_threshold": p.low_stock_threshold
                } for p in low_stock_products
            ],
            "top_selling_products": [
                {
                    "id": idx,
                    "name": name,
                    "total_sold": int(total_sold or 0),
                    "total_revenue": float(total_revenue or 0)
                } for idx, (name, total_sold, total_revenue) in enumerate(top_products, 1)
            ],
            "recent_sales": recent_sales,
            "recent_expenses": recent_expenses
        }