import uuid
import math
from sqlalchemy.orm import Session
from sqlalchemy import select, func, or_
from app.models.product import Product
from app.schemas.product_schema import ProductCreate, ProductUpdate


class ProductRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, data: ProductCreate) -> Product:
        product = Product(**data.model_dump())
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product

    def get_by_id(self, product_id: uuid.UUID) -> Product | None:
        return self.db.get(Product, product_id)

    def get_by_sku(self, sku: str) -> Product | None:
        stmt = select(Product).where(Product.sku == sku)
        return self.db.scalar(stmt)

    def get_all(
        self,
        page: int = 1,
        size: int = 10,
        search: str | None = None,
    ) -> tuple[list[Product], int]:
        stmt = select(Product)

        if search:
            pattern = f"%{search}%"
            stmt = stmt.where(
                or_(
                    Product.name.ilike(pattern),
                    Product.sku.ilike(pattern),
                )
            )

        total_stmt = select(func.count()).select_from(stmt.subquery())
        total: int = self.db.scalar(total_stmt) or 0

        offset = (page - 1) * size
        stmt = stmt.offset(offset).limit(size).order_by(Product.created_at.desc())
        products = list(self.db.scalars(stmt).all())

        return products, total

    def update(self, product: Product, data: ProductUpdate) -> Product:
        update_data = data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(product, field, value)
        self.db.commit()
        self.db.refresh(product)
        return product

    def delete(self, product: Product) -> None:
        self.db.delete(product)
        self.db.commit()

    def decrement_stock(self, product: Product, quantity: int) -> Product:
        product.stock_quantity -= quantity
        self.db.commit()
        self.db.refresh(product)
        return product

    def count_all(self) -> int:
        return self.db.scalar(select(func.count(Product.id))) or 0

    def count_low_stock(self, threshold: int) -> int:
        stmt = select(func.count(Product.id)).where(
            Product.stock_quantity <= threshold
        )
        return self.db.scalar(stmt) or 0
