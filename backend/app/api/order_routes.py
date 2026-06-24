import uuid
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.services.order_service import OrderService
from app.schemas.order_schema import (
    OrderCreate,
    OrderResponse,
    OrderListResponse,
)
from app.core.constants import ORDERS_TAG
from app.core.config import settings

router = APIRouter(prefix="/api/orders", tags=[ORDERS_TAG])


def get_order_service(db: Session = Depends(get_db)) -> OrderService:
    return OrderService(db)


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new order (auto-deducts stock)",
)
def create_order(
    data: OrderCreate,
    service: OrderService = Depends(get_order_service),
):
    return service.create_order(data)


@router.get(
    "",
    response_model=OrderListResponse,
    status_code=status.HTTP_200_OK,
    summary="List all orders with pagination",
)
def list_orders(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(settings.DEFAULT_PAGE_SIZE, ge=1, le=100, description="Page size"),
    service: OrderService = Depends(get_order_service),
):
    return service.get_orders(page=page, size=size)


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    status_code=status.HTTP_200_OK,
    summary="Get an order by ID (includes items)",
)
def get_order(
    order_id: uuid.UUID,
    service: OrderService = Depends(get_order_service),
):
    return service.get_order(order_id)


@router.delete(
    "/{order_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete an order",
)
def delete_order(
    order_id: uuid.UUID,
    service: OrderService = Depends(get_order_service),
):
    service.delete_order(order_id)
