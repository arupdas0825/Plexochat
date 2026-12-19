"""Use the disposable local MongoDB service only during tests."""

import os

import pytest

from app.core.config import settings
from app.db import mongo


@pytest.fixture(autouse=True, scope="session")
def local_mongo():
    if os.getenv("PLEXO_TEST_MONGO") != "1":
        yield
        return

    monkeypatch = pytest.MonkeyPatch()
    # Passing tlsCAFile implicitly enables TLS, which the stock mongo image lacks.
    uri = "mongodb://127.0.0.1:27018"
    monkeypatch.setattr(settings, "MONGODB_URI", uri)
    monkeypatch.setattr(settings, "MONGODB_DATABASE", "PlexoChat")
    monkeypatch.setattr(settings, "MONGODB_DB_NAME", None)
    client = mongo.AsyncIOMotorClient

    def connect(address, **options):
        assert address == uri
        options.pop("tlsCAFile", None)
        return client(address, **options)

    monkeypatch.setattr(mongo, "AsyncIOMotorClient", connect)

    yield
    monkeypatch.undo()
