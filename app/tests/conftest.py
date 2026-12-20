from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from httpx import AsyncClient, ASGITransport

from app.main import app
from app.db.session import get_db
from app.db.redis import redis_client
from app.dependencies.auth import get_current_user


@pytest.fixture
async def client(monkeypatch):

    async def override_get_db():
        yield None
    monkeypatch.setitem(
        app.dependency_overrides,
        get_db,
        override_get_db
    )

    monkeypatch.setattr(
        redis_client,
        "eval",
        AsyncMock(return_value=[1, 60])
    )

    async with AsyncClient(
        transport=ASGITransport(app=app),
        base_url="http://test"
    ) as test_client:

        yield test_client


@pytest.fixture
def authenticate(monkeypatch):

    def set_role(role):

        async def override_current_user():

            return SimpleNamespace(
                id=1,
                role=role,
                is_active=True
            )

        monkeypatch.setitem(
            app.dependency_overrides,
            get_current_user,
            override_current_user
        )

    return set_role 