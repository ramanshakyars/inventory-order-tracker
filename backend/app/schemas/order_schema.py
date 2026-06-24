import uuid
from decimal import Decimal
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from app.core.constants import OrderStatus


# ── Order Item Schemas ──────────────────────────────────────────────────────

class OrderItemRequest(BaseModel):
    product_id: uuid.UUID = Field(..., description="Product UUID")
    quantity: int = Field(..., gt=0, description="Quantity must be at least 1")


class OrderItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    product_id: uuid.UUID
    quantity: int
    unit_price: Decimal
    subtotal: Decimal


# ── Order Schemas ───────────────────────────────────────────────────────────

class OrderCreate(BaseModel):
    customer_id: uuid.UUID = Field(..., description="Customer UUID")
    items: list[OrderItemRequest] = Field(..., min_length=1, description="At least one item required")

    @field_validator("items")
    @classmethod
    def items_must_not_be_empty(cls, v: list[OrderItemRequest]) -> list[OrderItemRequest]:
        if not v:
            raise ValueError("Order must contain at least one item.")
        # Check for duplicate product_ids
        product_ids = [item.product_id for item in v]
        if len(product_ids) != len(set(product_ids)):
            raise ValueError("Duplicate product IDs in order items are not allowed.")
        return v


class OrderResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    customer_id: uuid.UUID
    total_amount: Decimal
    status: OrderStatus
    created_at: datetime
    items: list[OrderItemResponse] = []


class OrderStatusUpdate(BaseModel):
    status: OrderStatus = Field(..., description="New order status")


class OrderListResponse(BaseModel):
    items: list[OrderResponse]
    total: int
    page: int
    size: int
    pages: int
