"""Pytest fixtures using an isolated temporary SQLite database per test session."""

import sys
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

import app.models  # noqa: F401
from app.database.base import Base
from app.database.session import get_db
from app.main import app as fastapi_app
from app.services.seed_service import seed_roadmap_and_year


@pytest.fixture(scope="session")
def test_db_path(tmp_path_factory):
    return tmp_path_factory.mktemp("udaan_test_db") / "test_udaan_2027.db"


@pytest.fixture(scope="session")
def test_engine(test_db_path):
    engine = create_engine(
        f"sqlite:///{test_db_path.as_posix()}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    engine.dispose()


@pytest.fixture(scope="session")
def TestSessionLocal(test_engine):
    maker = sessionmaker(autocommit=False, autoflush=False, bind=test_engine, expire_on_commit=False)
    db = maker()
    try:
        seed_roadmap_and_year(db, year=2027)
    finally:
        db.close()
    return maker


@pytest.fixture()
def db_session(TestSessionLocal):
    db = TestSessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture()
def client(TestSessionLocal):
    def override_get_db():
        db = TestSessionLocal()
        try:
            yield db
        finally:
            db.close()

    fastapi_app.dependency_overrides[get_db] = override_get_db
    with TestClient(fastapi_app) as c:
        yield c
    fastapi_app.dependency_overrides.clear()
