from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db
from schemas.config import ConfigImport
from services import ConfigService

router = APIRouter(prefix="/config", tags=["config"])


@router.post("/import", status_code=200)
def import_config(
    data: ConfigImport, db: Session = Depends(get_db)
) -> dict[str, int]:
    return ConfigService(db).import_config(data)
