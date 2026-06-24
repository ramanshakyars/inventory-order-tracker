from enum import Enum


class OrderStatus(str, Enum):
    CREATED = "CREATED"
    PROCESSING = "PROCESSING"
    SHIPPED = "SHIPPED"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


class SortOrder(str, Enum):
    ASC = "asc"
    DESC = "desc"


# Tags for Swagger grouping
PRODUCTS_TAG = "Products"
CUSTOMERS_TAG = "Customers"
ORDERS_TAG = "Orders"
DASHBOARD_TAG = "Dashboard"
HEALTH_TAG = "Health"
