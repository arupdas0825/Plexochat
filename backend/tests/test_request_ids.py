"""Check request tracing through the actual FastAPI middleware."""

from uuid import UUID

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_request_ids_are_preserved_and_isolated():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        tagged = await client.get("/health", headers={"X-Request-ID": "client-42"})
        assert tagged.headers["X-Request-ID"] == "client-42"

        first = await client.get("/health")
        second = await client.get("/health")
        assert UUID(first.headers["X-Request-ID"]) != UUID(second.headers["X-Request-ID"])
