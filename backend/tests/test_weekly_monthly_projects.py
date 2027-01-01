def test_weekly_report_and_review(client):
    w1 = client.get("/api/weekly/1?year=2027")
    assert w1.status_code == 200
    body = w1.json()
    assert body["week_number"] == 1
    assert len(body["days"]) == 7

    upd = client.put(
        "/api/weekly/1?year=2027",
        json={
            "main_objective": "Finish remaining OOP classes",
            "targets": [{"title": "Complete 3 OOP classes", "completed": False}],
            "wins": "Started strong on Day 1",
            "rating": 5,
        },
    )
    assert upd.status_code == 200
    assert upd.json()["rating"] == 5
    assert len(upd.json()["targets"]) == 1


def test_monthly_report_and_review(client):
    m1 = client.get("/api/monthly/1?year=2027")
    assert m1.status_code == 200
    assert m1.json()["month_name"] == "January"

    upd = client.put("/api/monthly/1?year=2027", json={"wins": "OOP mastered", "rating": 4})
    assert upd.status_code == 200
    assert upd.json()["wins"] == "OOP mastered"
    assert upd.json()["rating"] == 4


def test_projects_crud(client):
    c = client.post(
        "/api/projects",
        json={
            "name": "UDAAN Test API",
            "tech_stack": "Python, FastAPI, SQLAlchemy",
            "status": "In Progress",
            "is_featured": True,
        },
    )
    assert c.status_code == 201
    pid = c.json()["id"]

    u = client.patch(f"/api/projects/{pid}", json={"status": "Completed"})
    assert u.status_code == 200
    assert u.json()["completed_date"] is not None

    assert client.delete(f"/api/projects/{pid}").status_code == 200
