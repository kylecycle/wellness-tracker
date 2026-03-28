from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from schemas import MedicationCreate, MedicationUpdate, MedicationResponse
from services import MedicationService

router = APIRouter(prefix="/users/{user_id}/medications", tags=["medications"])


@router.get("", response_model=list[MedicationResponse])
def list_medications(
    user_id: int,
    active_only: bool = Query(False),
    db: Session = Depends(get_db),
) -> list[MedicationResponse]:
    try:
        return MedicationService(db).list_medications(user_id, active_only=active_only)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("", response_model=MedicationResponse, status_code=201)
def create_medication(
    user_id: int, data: MedicationCreate, db: Session = Depends(get_db)
) -> MedicationResponse:
    try:
        return MedicationService(db).create_medication(user_id, data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch("/{medication_id}", response_model=MedicationResponse)
def update_medication(
    user_id: int,
    medication_id: int,
    data: MedicationUpdate,
    db: Session = Depends(get_db),
) -> MedicationResponse:
    try:
        return MedicationService(db).update_medication(user_id, medication_id, data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
