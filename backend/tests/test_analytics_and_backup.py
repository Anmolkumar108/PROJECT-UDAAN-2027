def test_analytics_and_csv_exports(client):
    res = client.get("/api/analytics?date_from=2027-01-01&date_to=2027-12-31")
    assert res.status_code == 200
    body = res.json()
    assert len(body["monthly_attendance"]) == 12
    assert len(body["roadmap_phase_completion"]) == 12
    assert "yearly_attendance_distribution" in body

    csv_att = client.get("/api/analytics/export/attendance.csv")
    assert csv_att.status_code == 200
    assert "text/csv" in csv_att.headers["content-type"]
    lines = csv_att.text.strip().splitlines()
    assert lines[0].startswith("date,status")
    assert len(lines) == 366  # header + 365 days

    csv_tasks = client.get("/api/analytics/export/tasks.csv?date_from=2027-01-01&date_to=2027-01-07")
    assert csv_tasks.status_code == 200
    assert "plan_date,day_number,task_id" in csv_tasks.text


def test_settings_update_and_export(client):
    s = client.get("/api/settings")
    assert s.status_code == 200
    assert s.json()["settings_map"]["timezone"] == "Asia/Kolkata"

    upd = client.put("/api/settings", json={"settings": {"owner_name": "Anmol"}})
    assert upd.status_code == 200
    assert upd.json()["settings_map"]["owner_name"] == "Anmol"

    bad = client.put("/api/settings", json={"settings": {"daily_study_target_hours": "99"}})
    assert bad.status_code == 422

    # Reset owner_name back to default
    client.put("/api/settings", json={"settings": {"owner_name": "Developer"}})
