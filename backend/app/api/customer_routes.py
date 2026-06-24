import uuid
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.services.customer_service import CustomerService
from app.schemas.customer_schema import (
    CustomerCreate,
    CustomerResponse,
    CustomerListResponse,
)
from app.core.constants import CUSTOMERS_TAG
from app.core.config import settings

router = APIRouter(prefix="/api/customers", tags=[CUSTOMERS_TAG])


def get_customer_service(db: Session = Depends(get_db)) -> CustomerService:
    return CustomerService(db)


@router.post(
    "",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new customer",
)
def create_customer(
    data: CustomerCreate,
    service: CustomerService = Depends(get_customer_service),
):
    return service.create_customer(data)


@router.get(
    "",
    response_model=CustomerListResponse,
    status_code=status.HTTP_200_OK,
    summary="List all customers with pagination and search",
)
def list_customers(
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(settings.DEFAULT_PAGE_SIZE, ge=1, le=100, description="Page size"),
    search: str | None = Query(None, description="Search by name or email"),
    service: CustomerService = Depends(get_customer_service),
):
    return service.get_customers(page=page, size=size, search=search)


@router.get(
    "/{customer_id}",
    response_model=CustomerResponse,
    status_code=status.HTTP_200_OK,
    summary="Get a customer by ID",
)
def get_customer(
    customer_id: uuid.UUID,
    service: CustomerService = Depends(get_customer_service),
):
    return service.get_customer(customer_id)


@router.delete(
    "/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a customer",
)
def delete_customer(
    customer_id: uuid.UUID,
    service: CustomerService = Depends(get_customer_service),
):
    service.delete_customer(customer_id)
