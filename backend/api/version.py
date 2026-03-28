import tomllib
from pathlib import Path

from fastapi import APIRouter

router = APIRouter()


def _read_version() -> str:
    pyproject = Path(__file__).parent.parent / "pyproject.toml"
    with open(pyproject, "rb") as f:
        data = tomllib.load(f)
    return data["project"]["version"]


APP_VERSION = _read_version()


@router.get("/version")
def get_version() -> dict[str, str]:
    return {"version": APP_VERSION}
