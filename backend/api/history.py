from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from schemas import DailyHistoryItem, WeeklyHistoryItem, MonthlyHistoryItem
from services import HistoryService

router = APIRouter(prefix="/users/{user_id}/history", tags=["history"])


@router.get("/daily", response_model=list[DailyHistoryItem])
def get_daily_history(
    user_id: int,
    start: date = Query(...),
    end: date = Query(...),
    db: Session = Depends(get_db),
) -> list[DailyHistoryItem]:
    try:
        return HistoryService(db).get_daily(user_id, start, end)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/weekly", response_model=list[WeeklyHistoryItem])
def get_weekly_history(
    user_id: int,
    start: date = Query(...),
    end: date = Query(...),
    db: Session = Depends(get_db),
) -> list[WeeklyHistoryItem]:
    try:
        return HistoryService(db).get_weekly(user_id, start, end)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/monthly", response_model=list[MonthlyHistoryItem])
def get_monthly_history(
    user_id: int,
    year: int = Query(...),
    month: int = Query(..., ge=1, le=12),
    db: Session = Depends(get_db),
) -> list[MonthlyHistoryItem]:
    try:
        return HistoryService(db).get_monthly(user_id, year, month)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
