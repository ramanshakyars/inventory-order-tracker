import uuid
import math
from sqlalchemy.orm import Session
from app.repositories.customer_repository import CustomerRepository
from app.schemas.customer_schema import (
    CustomerCreate,
    CustomerResponse,
    CustomerListResponse,
)
from app.core.exceptions import NotFoundException, ConflictException
from app.core.config import settings


class CustomerService:
    def __init__(self, db: Session):
        self.repo = CustomerRepository(db)

    def create_customer(self, data: CustomerCreate) -> CustomerResponse:
        existing = self.repo.get_by_email(data.email)
        if existing:
            raise ConflictException(
                f"Customer with email '{data.email}' already exists."
            )
        customer = self.repo.create(data)
        return CustomerResponse.model_validate(customer)

    def get_customer(self, customer_id: uuid.UUID) -> CustomerResponse:
        customer = self.repo.get_by_id(customer_id)
        if not customer:
            raise NotFoundException("Customer", str(customer_id))
        return CustomerResponse.model_validate(customer)

    def get_customers(
        self,
        page: int,
        size: int,
        search: str | None,
    ) -> CustomerListResponse:
        size = min(size, settings.MAX_PAGE_SIZE)
        customers, total = self.repo.get_all(page=page, size=size, search=search)
        pages = math.ceil(total / size) if size > 0 else 0
        return CustomerListResponse(
            items=[CustomerResponse.model_validate(c) for c in customers],
            total=total,
            page=page,
            size=size,
            pages=pages,
        )

    def delete_customer(self, customer_id: uuid.UUID) -> None:
        customer = self.repo.get_by_id(customer_id)
        if not customer:
            raise NotFoundException("Customer", str(customer_id))
        self.repo.delete(customer)
