import uuid
from sqlalchemy.orm import Session
from sqlalchemy import select, func, or_
from app.models.customer import Customer
from app.schemas.customer_schema import CustomerCreate


class CustomerRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: CustomerCreate) -> Customer:
        customer = Customer(**data.model_dump())
        self.db.add(customer)
        self.db.commit()
        self.db.refresh(customer)
        return customer

    def get_by_id(self, customer_id: uuid.UUID) -> Customer | None:
        return self.db.get(Customer, customer_id)

    def get_by_email(self, email: str) -> Customer | None:
        stmt = select(Customer).where(Customer.email == email)
        return self.db.scalar(stmt)

    def get_all(
        self,
        page: int = 1,
        size: int = 10,
        search: str | None = None,
    ) -> tuple[list[Customer], int]:
        stmt = select(Customer)

        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Customer.full_name.ilike(pattern),
                    Customer.email.ilike(pattern),
                )
            )

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total: int = self.db.scalar(total_stmt) or 0

        offset = (page - 1) * size
        stmt = stmt.offset(offset).limit(size).order_by(Customer.created_at.desc())
        customers = list(self.db.scalars(stmt).all())

        return customers, total

    def delete(self, customer: Customer) -> None:
        self.db.delete(customer)
        self.db.commit()

    def count_all(self) -> int:
        return self.db.scalar(select(func.count(Customer.id))) or 0
