def test_free_user_can_access_basic_dashboard(client, free_headers):
    response = client.get("/api/dashboard", headers=free_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["tier"] == "free"
    assert "usage" in body["widgets"]


def test_free_user_can_access_basic_reports(client, free_headers):
    response = client.get("/api/reports/basic", headers=free_headers)

    assert response.status_code == 200
    assert response.json()["report"] == "basic_usage"


def test_free_user_cannot_access_documented_premium_feature(client, free_headers):
    response = client.get("/api/features/premium-analytics", headers=free_headers)

    assert response.status_code == 403
    assert "premium" in response.json()["detail"]


def test_premium_user_can_access_documented_premium_feature(client, premium_headers):
    response = client.get("/api/features/premium-analytics", headers=premium_headers)

    assert response.status_code == 200
    body = response.json()
    assert body["feature"] == "premium_analytics"
    assert "premium_metrics" in body


def test_grace_period_user_can_access_documented_premium_feature(client, grace_headers):
    response = client.get("/api/features/premium-analytics", headers=grace_headers)

    assert response.status_code == 200
    assert response.json()["feature"] == "premium_analytics"


def test_expired_grace_user_cannot_access_documented_premium_feature(client, expired_grace_headers):
    response = client.get("/api/features/premium-analytics", headers=expired_grace_headers)

    assert response.status_code == 403


def test_billing_status_exposes_effective_premium_access(client, premium_headers, grace_headers, free_headers, expired_grace_headers):
    premium = client.get("/api/billing/status", headers=premium_headers)
    grace = client.get("/api/billing/status", headers=grace_headers)
    free = client.get("/api/billing/status", headers=free_headers)
    expired = client.get("/api/billing/status", headers=expired_grace_headers)

    assert premium.json()["premium_access"] is True
    assert grace.json()["premium_access"] is True
    assert free.json()["premium_access"] is False
    assert expired.json()["premium_access"] is False
