from sqlalchemy.orm import Session
from app.repositories.product_repository import ProductRepository
from app.repositories.customer_repository import CustomerRepository
from app.repositories.order_repository import OrderRepository
from app.schemas.dashboard_schema import DashboardResponse
from app.core.config import settings


class DashboardService:
    def __init__(self, db: Session):
        self.product_repo = ProductRepository(db)
        self.customer_repo = CustomerRepository(db)
        self.order_repo = OrderRepository(db)

    def get_summary(self) -> DashboardResponse:
        total_products = self.product_repo.count_all()
        total_customers = self.customer_repo.count_all()
        total_orders = self.order_repo.count_all()
        low_stock_products = self.product_repo.count_low_stock(
            threshold=settings.LOW_STOCK_THRESHOLD
        )

        return DashboardResponse(
            totalProducts=total_products,
            totalCustomers=total_customers,
            totalOrders=total_orders,
            lowStockProducts=low_stock_products,
        )
