def test_study_session_does_not_autocomplete_tasks(client):
    # Check tasks before logging study session
    plan_before = client.get("/api/daily-plans/2027-01-02").json()
    assert all(not t["is_completed"] for t in plan_before["tasks"])

    res = client.post(
        "/api/study-sessions",
        json={
            "session_date": "2027-01-02",
            "category": "OOP",
            "title": "Encapsulation deep dive",
            "started_at": "2027-01-02T09:00:00",
            "ended_at": "2027-01-02T11:30:00",
        },
    )
    assert res.status_code == 201
    sess = res.json()
    assert sess["duration_minutes"] == 150

    plan_after = client.get("/api/daily-plans/2027-01-02").json()
    assert plan_after["study_hours_logged"] == 2.5
    # Study hours MUST NOT auto-complete tasks
    assert all(not t["is_completed"] for t in plan_after["tasks"])

    # Invalid window rejected
    bad = client.post(
        "/api/study-sessions",
        json={
            "session_date": "2027-01-02",
            "category": "Python",
            "started_at": "2027-01-02T12:00:00",
            "ended_at": "2027-01-02T10:00:00",
        },
    )
    assert bad.status_code == 422

    # Clean up
    assert client.delete(f"/api/study-sessions/{sess['id']}").status_code == 200
