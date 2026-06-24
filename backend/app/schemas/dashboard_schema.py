from pydantic import BaseModel, Field


class DashboardResponse(BaseModel):
    totalProducts: int = Field(..., description="Total number of products")
    totalCustomers: int = Field(..., description="Total number of customers")
    totalOrders: int = Field(..., description="Total number of orders")
    lowStockProducts: int = Field(..., description="Number of products with low stock")
