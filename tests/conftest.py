import pytest
from fastapi.testclient import TestClient
from app.main import app
@pytest.fixture
def client(): return TestClient(app)
@pytest.fixture
def headers():
    return {"feed": {"Authorization":"Bearer alder-feed-demo"}, "ops":{"Authorization":"Bearer alder-ops-demo"}, "finance":{"Authorization":"Bearer alder-finance-demo"}, "birch_feed":{"Authorization":"Bearer birch-feed-demo"}, "birch_ops":{"Authorization":"Bearer birch-ops-demo"}}
