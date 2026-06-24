import uuid
import math
from decimal import Decimal
from sqlalchemy.orm import Session
from app.repositories.order_repository import OrderRepository
from app.repositories.product_repository import ProductRepository
from app.repositories.customer_repository import CustomerRepository
from app.schemas.order_schema import (
    OrderCreate,
    OrderResponse,
    OrderListResponse,
)
from app.core.exceptions import (
    NotFoundException,
    InsufficientStockException,
    BadRequestException,
)
from app.core.config import settings


class OrderService:
    def __init__(self, db: Session):
        self.db = db
        self.order_repo = OrderRepository(db)
        self.product_repo = ProductRepository(db)
        self.customer_repo = CustomerRepository(db)

    def create_order(self, data: OrderCreate) -> OrderResponse:
        # Validate customer exists
        customer = self.customer_repo.get_by_id(data.customer_id)
        if not customer:
            raise NotFoundException("Customer", str(data.customer_id))

        items_data = []
        total_amount = Decimal("0.00")

        for item_req in data.items:
            product = self.product_repo.get_by_id(item_req.product_id)
            if not product:
                raise NotFoundException("Product", str(item_req.product_id))

            if product.stock_quantity < item_req.quantity:
                raise InsufficientStockException(
                    product_name=product.name,
                    available=product.stock_quantity,
                    requested=item_req.quantity,
                )

            unit_price = Decimal(str(product.price))
            subtotal = unit_price * item_req.quantity
            total_amount += subtotal

            items_data.append(
                {
                    "product_id": product.id,
                    "quantity": item_req.quantity,
                    "unit_price": unit_price,
                    "subtotal": subtotal,
                }
            )

        # Deduct stock for all products first (pre-validation passed)
        for item_req in data.items:
            product = self.product_repo.get_by_id(item_req.product_id)
            self.product_repo.decrement_stock(product, item_req.quantity)

        # Persist order and items
        order = self.order_repo.create_order(
            customer_id=data.customer_id,
            total_amount=total_amount,
            items_data=items_data,
        )

        # Refresh order with items
        refreshed = self.order_repo.get_by_id(order.id)
        return OrderResponse.model_validate(refreshed)

    def get_order(self, order_id: uuid.UUID) -> OrderResponse:
        order = self.order_repo.get_by_id(order_id)
        if not order:
            raise NotFoundException("Order", str(order_id))
        return OrderResponse.model_validate(order)

    def get_orders(self, page: int, size: int) -> OrderListResponse:
        size = min(size, settings.MAX_PAGE_SIZE)
        orders, total = self.order_repo.get_all(page=page, size=size)
        pages = math.ceil(total / size) if size > 0 else 0
        return OrderListResponse(
            items=[OrderResponse.model_validate(o) for o in orders],
            total=total,
            page=page,
            size=size,
            pages=pages,
        )

    def delete_order(self, order_id: uuid.UUID) -> None:
        order = self.order_repo.get_by_id(order_id)
        if not order:
            raise NotFoundException("Order", str(order_id))
        self.order_repo.delete(order)
