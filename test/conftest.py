import pytest

from app.database.db import Base, engine
from app.models import User  # noqa: F401 — registers the table metadata


@pytest.fixture(scope="session", autouse=True)
def create_tables():
    Base.metadata.create_all(engine)