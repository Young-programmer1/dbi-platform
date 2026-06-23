from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from datetime import datetime
from typing import Optional
from app.database import get_db
from app.models import User
from app.auth.jwt import get_current_user
from app.services.reports import ReportsService

router = APIRouter(prefix="/reports", tags=["Reports"])

@router.get("/")
def generate_report(
    period: str = Query("monthly", regex="^(daily|weekly|monthly|yearly)$"),
    start_date: Optional[datetime] = None,
    end_date: Optional[datetime] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    return ReportsService.generate_report(db, current_user.id, period, start_date, end_date)