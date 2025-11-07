# src/api/v1/endpoints/manager.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from src.db.database import get_db
from src.schemas.manager import ManagerDashboardResponse
from src.services.manager_service import get_manager_dashboard_data

router = APIRouter(prefix="/api/v1/manager", tags=["Manager Dashboard"])

@router.get("/{manager_id}/dashboard", response_model=ManagerDashboardResponse)
async def get_manager_dashboard(manager_id: int, db: AsyncSession = Depends(get_db)):
    """
    Returns KPI metrics and team snapshot for a specific manager.
    (No raw SQL — uses the service abstraction)
    """
    try:
        data = await get_manager_dashboard_data(db, manager_id)
        if not data:
            raise HTTPException(status_code=404, detail="Manager not found or has no team data.")
        return data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching manager dashboard: {str(e)}",
        )
