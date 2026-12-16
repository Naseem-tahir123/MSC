import pytest


@pytest.mark.django_db
def test_health_reports_db_status(client):
    response = client.get("/api/health")
    body = response.json()
    assert body["checks"]["db"] == "ok"
    assert response.status_code in (200, 503)  # 503 if Redis isn't running locally
