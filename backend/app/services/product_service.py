import uuid
import math
from sqlalchemy.orm import Session
from app.repositories.product_repository import ProductRepository
from app.schemas.product_schema import (
    ProductCreate,
    ProductUpdate,
    ProductResponse,
    ProductListResponse,
)
from app.core.exceptions import NotFoundException, ConflictException
from app.core.config import settings


class ProductService:
    def __init__(self, db: Session):
        self.repo = ProductRepository(db)

    def create_product(self, data: ProductCreate) -> ProductResponse:
        existing = self.repo.get_by_sku(data.sku)
        if existing:
            raise ConflictException(
                f"Product with SKU '{data.sku}' already exists."
            )
        product = self.repo.create(data)
        return ProductResponse.model_validate(product)

    def get_product(self, product_id: uuid.UUID) -> ProductResponse:
        product = self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product", str(product_id))
        return ProductResponse.model_validate(product)

    def get_products(
        self,
        page: int,
        size: int,
        search: str | None,
    ) -> ProductListResponse:
        size = min(size, settings.MAX_PAGE_SIZE)
        products, total = self.repo.get_all(page=page, size=size, search=search)
        pages = math.ceil(total / size) if size > 0 else 0
        return ProductListResponse(
            items=[ProductResponse.model_validate(p) for p in products],
            total=total,
            page=page,
            size=size,
            pages=pages,
        )

    def update_product(
        self, product_id: uuid.UUID, data: ProductUpdate
    ) -> ProductResponse:
        product = self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product", str(product_id))

        # Check SKU uniqueness if SKU is being updated
        if data.sku and data.sku != product.sku:
            existing = self.repo.get_by_sku(data.sku)
            if existing:
                raise ConflictException(
                    f"Product with SKU '{data.sku}' already exists."
                )

        updated = self.repo.update(product, data)
        return ProductResponse.model_validate(updated)

    def delete_product(self, product_id: uuid.UUID) -> None:
        product = self.repo.get_by_id(product_id)
        if not product:
            raise NotFoundException("Product", str(product_id))
        self.repo.delete(product)
