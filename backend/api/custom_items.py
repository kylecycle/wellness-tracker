from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from database import get_db
from schemas import (
    CustomItemDefinitionCreate,
    CustomItemDefinitionUpdate,
    CustomItemDefinitionResponse,
)
from services import CustomItemService

router = APIRouter(
    prefix="/users/{user_id}/custom-item-definitions",
    tags=["custom-items"],
)


@router.get("", response_model=list[CustomItemDefinitionResponse])
def list_definitions(
    user_id: int,
    active_only: bool = Query(False),
    db: Session = Depends(get_db),
) -> list[CustomItemDefinitionResponse]:
    try:
        return CustomItemService(db).list_definitions(user_id, active_only=active_only)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("", response_model=CustomItemDefinitionResponse, status_code=201)
def create_definition(
    user_id: int,
    data: CustomItemDefinitionCreate,
    db: Session = Depends(get_db),
) -> CustomItemDefinitionResponse:
    try:
        return CustomItemService(db).create_definition(user_id, data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.patch("/{definition_id}", response_model=CustomItemDefinitionResponse)
def update_definition(
    user_id: int,
    definition_id: int,
    data: CustomItemDefinitionUpdate,
    db: Session = Depends(get_db),
) -> CustomItemDefinitionResponse:
    try:
        return CustomItemService(db).update_definition(user_id, definition_id, data)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
