from datetime import date

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from schemas import (
    DailyEntryCreate,
    DailyEntryUpdate,
    DailyEntryResponse,
    MedicationLogUpdate,
    MedicationLogResponse,
    CustomItemLogCreate,
    CustomItemLogUpdate,
    CustomItemLogResponse,
)
from services import DailyEntryService, DuplicateEntryError

router = APIRouter(prefix="/users/{user_id}/entries", tags=["entries"])


@router.get("", response_model=DailyEntryResponse | None)
def get_entry(
    user_id: int,
    entry_date: date,
    db: Session = Depends(get_db),
) -> DailyEntryResponse | None:
    try:
        return DailyEntryService(db).get_entry(user_id, entry_date)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("", response_model=DailyEntryResponse, status_code=201)
def create_entry(
    user_id: int,
    data: DailyEntryCreate,
    db: Session = Depends(get_db),
) -> DailyEntryResponse:
    try:
        return DailyEntryService(db).create_entry(user_id, data)
    except DuplicateEntryError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.delete("/{entry_date}", status_code=204)
def delete_entry(
    user_id: int,
    entry_date: date,
    db: Session = Depends(get_db),
) -> None:
    try:
        DailyEntryService(db).delete_entry(user_id, entry_date)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch("/{entry_date}", response_model=DailyEntryResponse)
def update_entry(
    user_id: int,
    entry_date: date,
    data: DailyEntryUpdate,
    db: Session = Depends(get_db),
) -> DailyEntryResponse:
    try:
        return DailyEntryService(db).update_entry(user_id, entry_date, data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch("/{entry_date}/medications/{medication_id}", response_model=MedicationLogResponse)
def set_medication_taken(
    user_id: int,
    entry_date: date,
    medication_id: int,
    data: MedicationLogUpdate,
    db: Session = Depends(get_db),
) -> MedicationLogResponse:
    try:
        return DailyEntryService(db).set_medication_taken(
            user_id, entry_date, medication_id, data
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/{entry_date}/custom-items", response_model=CustomItemLogResponse, status_code=201)
def add_custom_item_log(
    user_id: int,
    entry_date: date,
    data: CustomItemLogCreate,
    db: Session = Depends(get_db),
) -> CustomItemLogResponse:
    try:
        return DailyEntryService(db).add_custom_item_log(user_id, entry_date, data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch(
    "/{entry_date}/custom-items/{log_id}", response_model=CustomItemLogResponse
)
def update_custom_item_log(
    user_id: int,
    entry_date: date,
    log_id: int,
    data: CustomItemLogUpdate,
    db: Session = Depends(get_db),
) -> CustomItemLogResponse:
    try:
        return DailyEntryService(db).update_custom_item_log(
            user_id, entry_date, log_id, data
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
