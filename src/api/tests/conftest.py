import os

# Required settings must be present before `app.config.get_settings()` is
# first called (app.main calls it at import time), so set these before any
# `from app...` import below.
os.environ.setdefault("PROJECT_ENDPOINT", "https://test-foundry.services.ai.azure.com/api/projects/test-project")
os.environ.setdefault("ENVIRONMENT", "test")

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> TestClient:
    return TestClient(app)
