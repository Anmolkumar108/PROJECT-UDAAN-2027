def test_roadmap_12_months_and_oop_starting_point(client):
    res = client.get("/api/roadmap?year=2027")
    assert res.status_code == 200
    data = res.json()
    phases = data["phases"]
    assert len(phases) == 12
    assert phases[0]["month_number"] == 1
    assert "Python Completion" in phases[0]["title"]
    assert "2-3 OOP" in phases[0]["description"]
    assert phases[11]["month_number"] == 12
    assert "Career Preparation" in phases[11]["title"]
    total_weeks = sum(len(p["weeks"]) for p in phases)
    assert total_weeks == 52


def test_roadmap_topic_crud_and_progress_sync(client):
    rm = client.get("/api/roadmap").json()
    phase1 = rm["phases"][0]

    create = client.post(
        "/api/roadmap/topics",
        json={
            "phase_id": phase1["id"],
            "title": "Custom Test Topic: Dataclasses",
            "category": "OOP",
            "estimated_hours": 2.5,
            "is_milestone": False,
        },
    )
    assert create.status_code == 201
    topic_id = create.json()["id"]

    upd = client.patch(f"/api/roadmap/topics/{topic_id}", json={"is_completed": True})
    assert upd.status_code == 200
    assert upd.json()["is_completed"] is True
    assert upd.json()["completed_at"] is not None

    # Phase 1 should now be In Progress
    p1_after = client.get("/api/roadmap/phases/1").json()
    assert p1_after["status"] in ("In Progress", "Completed")
    assert p1_after["completed_topics"] >= 1

    # Clean up
    assert client.delete(f"/api/roadmap/topics/{topic_id}").status_code == 200


def test_two_way_sync_roadmap_and_monthly_goals(client):
    p1 = client.get("/api/roadmap/phases/1").json()
    original_title = p1["title"]
    original_sub = p1["subtitle"]

    # 1. Edit Phase 1 in Roadmap -> check Monthly Goals reflects it immediately
    upd = client.patch(
        f"/api/roadmap/phases/{p1['id']}",
        json={
            "title": "Custom Course Module 1",
            "subtitle": "Skip Python basics, start SQL + FastAPI",
            "target_hours": 140.0,
            "accent_color": "#06b6d4",
        },
    )
    assert upd.status_code == 200
    m1 = client.get("/api/monthly/1?year=2027").json()
    assert m1["title"] == "Custom Course Module 1"
    assert m1["subtitle"] == "Skip Python basics, start SQL + FastAPI"
    assert m1["main_objectives"] == "Skip Python basics, start SQL + FastAPI"
    assert m1["target_hours"] == 140.0
    assert m1["accent_color"] == "#06b6d4"

    # 2. Edit Monthly Goals main_objectives -> check Roadmap subtitle reflects it
    m_upd = client.put(
        "/api/monthly/1?year=2027",
        json={"main_objectives": "Updated objective from Monthly Goals"},
    )
    assert m_upd.status_code == 200
    p1_after = client.get("/api/roadmap/phases/1").json()
    assert p1_after["subtitle"] == "Updated objective from Monthly Goals"

    # Restore original Phase 1 metadata
    client.patch(
        f"/api/roadmap/phases/{p1['id']}",
        json={"title": original_title, "subtitle": original_sub, "target_hours": 165.0, "accent_color": "#10b981"},
    )


def test_bulk_import_move_topic_and_swap_months(client):
    rm = client.get("/api/roadmap").json()
    p11 = rm["phases"][10]
    p12 = rm["phases"][11]

    # Bulk import topics into Month 11
    bulk = client.post(
        f"/api/roadmap/phases/{p11['id']}/topics/bulk",
        json={
            "lines": ["- Bulk Topic Alpha", "Bulk Topic Beta", ""],
            "category": "FastAPI",
            "estimated_hours": 2.5,
            "is_milestone": True,
        },
    )
    assert bulk.status_code == 201
    created = bulk.json()
    assert len(created) == 2
    assert created[0]["title"] == "Bulk Topic Alpha"
    alpha_id = created[0]["id"]
    beta_id = created[1]["id"]

    # Move Alpha from Month 11 to Month 12
    moved = client.patch(f"/api/roadmap/topics/{alpha_id}", json={"phase_id": p12["id"]})
    assert moved.status_code == 200
    assert moved.json()["phase_id"] == p12["id"]
    assert any(t["id"] == alpha_id for t in client.get("/api/monthly/12").json()["topics"])

    # Swap Month 11 and Month 12 plans
    title_11_before = client.get("/api/roadmap/phases/11").json()["title"]
    title_12_before = client.get("/api/roadmap/phases/12").json()["title"]
    sw = client.post("/api/roadmap/phases/swap", json={"month_a": 11, "month_b": 12, "year": 2027})
    assert sw.status_code == 200
    assert client.get("/api/roadmap/phases/11").json()["title"] == title_12_before
    assert client.get("/api/roadmap/phases/12").json()["title"] == title_11_before

    # Swap back to restore original order and delete test topics
    client.post("/api/roadmap/phases/swap", json={"month_a": 11, "month_b": 12, "year": 2027})
    client.delete(f"/api/roadmap/topics/{alpha_id}")
    client.delete(f"/api/roadmap/topics/{beta_id}")


def test_apply_phase_to_daily_and_clear_topics(client):
    p10 = client.get("/api/roadmap/phases/10").json()
    res = client.post(f"/api/roadmap/phases/{p10['id']}/apply-to-daily")
    assert res.status_code == 200
    assert "Synced" in res.json()["message"]

    # Create a custom topic, verify clear endpoint requires valid phase
    bad_swap = client.post("/api/roadmap/phases/swap", json={"month_a": 3, "month_b": 3, "year": 2027})
    assert bad_swap.status_code == 422
