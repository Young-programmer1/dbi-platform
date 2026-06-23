from sqlalchemy.orm import Session
from app.models import Product, Sale, SaleItem
from app.schemas.sale import SaleCreate
from fastapi import HTTPException

class SalesService:
    @staticmethod
    def create_sale(db: Session, sale_data: SaleCreate, user_id: int):
        total_amount = 0
        sale_items = []

        for item in sale_data.items:
            product = db.query(Product).filter(
                Product.id == item.product_id,
                Product.user_id == user_id
            ).first()
            
            if not product:
                raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
            
            if product.stock_quantity < item.quantity:
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient stock for {product.name}. Available: {product.stock_quantity}"
                )

            item_total = product.selling_price * item.quantity
            total_amount += item_total

            # Update stock
            product.stock_quantity -= item.quantity

            sale_items.append({
                "product_id": product.id,
                "quantity": item.quantity,
                "unit_price": product.selling_price,
                "total_price": item_total
            })

        # Create sale
        sale = Sale(
            user_id=user_id,
            total_amount=total_amount,
            notes=sale_data.notes
        )
        db.add(sale)
        db.flush()

        # Create sale items
        for item_data in sale_items:
            sale_item = SaleItem(
                sale_id=sale.id,
                **item_data
            )
            db.add(sale_item)

        db.commit()
        db.refresh(sale)
        return sale

    @staticmethod
    def get_sales(db: Session, user_id: int, skip: int = 0, limit: int = 100):
        return db.query(Sale).filter(
            Sale.user_id == user_id
        ).order_by(Sale.sale_date.desc()).offset(skip).limit(limit).all()