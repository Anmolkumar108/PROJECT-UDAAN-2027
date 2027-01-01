def test_health_endpoint(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert body["app"] == "UDAAN 2027"
    assert body["timezone"] == "Asia/Kolkata"
    assert body["database"] == "connected"


def test_dashboard_live_metrics(client):
    res = client.get("/api/dashboard")
    assert res.status_code == 200
    data = res.json()
    assert data["total_days"] == 365
    assert 1 <= data["day_number"] <= 365
    assert data["roadmap_total_topics"] >= 100
    assert data["today_plan"]["plan_date"] is not None
    assert data["current_phase"]["month_number"] >= 1
    assert isinstance(data["upcoming_milestones"], list)
    assert data["daily_study_target_hours"] == 6.0


def test_frontend_index_served(client):
    res = client.get("/")
    assert res.status_code == 200
    assert "UDAAN 2027" in res.text
