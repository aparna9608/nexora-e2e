import pytest


@pytest.mark.api
@pytest.mark.smoke
def test_health_endpoint(api_context):
    response = api_context.get("/health")
    assert response.status == 200
    payload = response.json()
    assert payload.get("status") in {"ok", "healthy"}
