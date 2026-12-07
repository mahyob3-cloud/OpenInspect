import os
import tempfile

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(monkeypatch):
    handle, db_path = tempfile.mkstemp(suffix=".db")
    os.close(handle)
    monkeypatch.setenv("OPENINSPECT_DATABASE_URL", f"sqlite:///{db_path}")

    # Import after setting the database URL so the app binds to the test database.
    import importlib
    import openinspect.config
    import openinspect.database
    import openinspect.models
    import openinspect.main

    importlib.reload(openinspect.config)
    importlib.reload(openinspect.database)
    importlib.reload(openinspect.models)
    importlib.reload(openinspect.main)

    with TestClient(openinspect.main.app) as test_client:
        yield test_client

    try:
        os.remove(db_path)
    except FileNotFoundError:
        pass
