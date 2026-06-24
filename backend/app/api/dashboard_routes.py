from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.dependencies.database import get_db
from app.services.dashboard_service import DashboardService
from app.schemas.dashboard_schema import DashboardResponse
from app.core.constants import DASHBOARD_TAG

router = APIRouter(prefix="/api/dashboard", tags=[DASHBOARD_TAG])


def get_dashboard_service(db: Session = Depends(get_db)) -> DashboardService:
    return DashboardService(db)


@router.get(
    "",
    response_model=DashboardResponse,
    status_code=status.HTTP_200_OK,
    summary="Get inventory and order summary dashboard",
)
def get_dashboard(
    service: DashboardService = Depends(get_dashboard_service),
):
    return service.get_summary()
