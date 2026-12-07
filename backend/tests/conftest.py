from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import BigInteger, create_engine, event
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.ext.compiler import compiles
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.api.v1.endpoints import passkeys
from app.auth.dependencies import get_current_user
from app.core.database import Base, get_db
from app.main import app as api_app
import app.models  # noqa: F401, E402 - carga todas las tablas en metadata


@compiles(BigInteger, "sqlite")
def _bigint_as_integer(_type, _compiler, **_kwargs):
    return "INTEGER"


@compiles(JSONB, "sqlite")
def _jsonb_as_json(_type, _compiler, **_kwargs):
    return "JSON"


@compiles(UUID, "sqlite")
def _uuid_as_char(_type, _compiler, **_kwargs):
    return "CHAR(36)"


@pytest.fixture
def db() -> Iterator[Session]:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    event.listen(
        engine,
        "connect",
        lambda connection, _: connection.execute("PRAGMA foreign_keys=ON"),
    )
    Base.metadata.create_all(engine)
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    session = session_factory()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(engine)
        engine.dispose()


@pytest.fixture
def client(db: Session, monkeypatch: pytest.MonkeyPatch) -> Iterator[TestClient]:
    def get_test_db() -> Iterator[Session]:
        yield db

    api_app.dependency_overrides[get_db] = get_test_db
    api_app.dependency_overrides.pop(get_current_user, None)
    monkeypatch.setattr(passkeys, "enforce_rate_limit", lambda *_args, **_kwargs: None)
    try:
        with TestClient(api_app) as test_client:
            yield test_client
    finally:
        api_app.dependency_overrides.clear()


@pytest.fixture
def act_as() -> Iterator:
    def set_user(user) -> None:
        api_app.dependency_overrides[get_current_user] = lambda: user

    yield set_user
    api_app.dependency_overrides.pop(get_current_user, None)
