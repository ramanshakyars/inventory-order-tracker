import uuid
from decimal import Decimal
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import select, func
from app.models.order import Order
from app.models.order_item import OrderItem
from app.schemas.order_schema import OrderCreate


class OrderRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_order(
        self,
        customer_id: uuid.UUID,
        total_amount: Decimal,
        items_data: list[dict],
    ) -> Order:
        """
        Creates an order and its items in a single atomic transaction.
        items_data: list of dicts with keys: product_id, quantity, unit_price, subtotal
        """
        order = Order(
            customer_id=customer_id,
            total_amount=total_amount,
        )
        self.db.add(order)
        self.db.flush()  # Flush to get the order.id before creating items

        for item in items_data:
            order_item = OrderItem(
                order_id=order.id,
                product_id=item["product_id"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
                subtotal=item["subtotal"],
            )
            self.db.add(order_item)

        self.db.commit()
        self.db.refresh(order)
        return order

    def get_by_id(self, order_id: uuid.UUID) -> Order | None:
        stmt = (
            select(Order)
            .options(joinedload(Order.items))
            .where(Order.id == order_id)
        )
        return self.db.scalar(stmt)

    def get_all(
        self,
        page: int = 1,
        size: int = 10,
    ) -> tuple[list[Order], int]:
        total_stmt = select(func.count(Order.id))
        total: int = self.db.scalar(total_stmt) or 0

        offset = (page - 1) * size
        stmt = (
            select(Order)
            .options(joinedload(Order.items))
            .offset(offset)
            .limit(size)
            .order_by(Order.created_at.desc())
        )
        orders = list(self.db.scalars(stmt).unique().all())
        return orders, total

    def delete(self, order: Order) -> None:
        self.db.delete(order)
        self.db.commit()

    def count_all(self) -> int:
        return self.db.scalar(select(func.count(Order.id))) or 0
