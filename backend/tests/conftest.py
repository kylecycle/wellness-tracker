import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

# Ensure backend is importable
sys.path.insert(0, str(Path(__file__).parent.parent))

from database import get_db  # noqa: E402
from models import Base  # noqa: E402
from main import app  # noqa: E402

TEST_DATABASE_URL = "sqlite://"  # in-memory


@pytest.fixture(scope="function")
def db() -> Session:  # type: ignore[misc]
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        # StaticPool ensures all connections share the same in-memory database
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)


@pytest.fixture(scope="function")
def client(db: Session):  # type: ignore[misc]
    def override_get_db():
        try:
            yield db
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()
