def test_all_365_daily_plans_exist_and_not_auto_completed(client):
    jan = client.get("/api/daily-plans?month=1").json()
    assert len(jan) == 31
    assert jan[0]["plan_date"] == "2027-01-01"
    assert jan[0]["day_number"] == 1
    assert "OOP" in jan[0]["main_objective"]
    # Verify NO task was automatically marked complete during seeding
    assert all(not t["is_completed"] for t in jan[0]["tasks"])

    dec = client.get("/api/daily-plans?month=12").json()
    assert len(dec) == 31
    assert dec[-1]["plan_date"] == "2027-12-31"
    assert dec[-1]["day_number"] == 365


def test_task_crud_and_search(client):
    create_res = client.post(
        "/api/tasks",
        json={
            "plan_date": "2027-02-10",
            "title": "UniqueTestBinarySearchDrill",
            "category": "DSA",
            "priority": "High",
            "is_required": True,
            "estimated_minutes": 45,
        },
    )
    assert create_res.status_code == 201
    task = create_res.json()
    assert task["is_completed"] is False
    task_id = task["id"]

    search = client.get("/api/tasks?q=UniqueTestBinarySearchDrill")
    assert search.status_code == 200
    assert any(t["id"] == task_id for t in search.json())

    upd = client.patch(f"/api/tasks/{task_id}", json={"actual_minutes": 50, "notes": "Solved O(log n)"})
    assert upd.status_code == 200
    assert upd.json()["actual_minutes"] == 50

    dele = client.delete(f"/api/tasks/{task_id}")
    assert dele.status_code == 200
    assert client.get(f"/api/tasks/{task_id}").status_code == 404


def test_daily_plan_reflection_and_mood(client):
    res = client.put(
        "/api/daily-plans/2027-01-01",
        json={"mood": "Focused", "reflection": "Day 1 completed strong.", "notes": "OOP notes updated"},
    )
    assert res.status_code == 200
    body = res.json()
    assert body["mood"] == "Focused"
    assert body["reflection"] == "Day 1 completed strong."
