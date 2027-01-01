# UDAAN 2027 — API Endpoint Guide

Base URL: `http://127.0.0.1:8000`
Interactive OpenAPI Docs: `http://127.0.0.1:8000/api/docs`

| Group | Method & Path | Purpose |
| --- | --- | --- |
| Health | `GET /api/health` | Server health, IST timestamp & DB check |
| Dashboard | `GET /api/dashboard` | Live aggregated KPIs, today's plan, phase, milestones, activity |
| Dashboard | `GET /api/dashboard/meta` | Shared dropdown enums/constants |
| Roadmap | `GET /api/roadmap?year=2027` | Full 12-phase roadmap with weeks & topics |
| Roadmap | `GET /api/roadmap/phases/{month}` | Single phase details |
| Roadmap | `PATCH /api/roadmap/phases/{id}` | Edit phase details/target hours |
| Roadmap | `PATCH /api/roadmap/weeks/{id}` | Edit week milestone title/objective |
| Roadmap | `POST /api/roadmap/topics` | Add custom topic or milestone |
| Roadmap | `PATCH /api/roadmap/topics/{id}` | Toggle completion or edit topic |
| Roadmap | `DELETE /api/roadmap/topics/{id}` | Remove topic |
| Daily Plans | `GET /api/daily-plans?month=1` | List daily plans by month or range |
| Daily Plans | `GET /api/daily-plans/{YYYY-MM-DD}` | Fetch (or initialize) a day's plan |
| Daily Plans | `PUT /api/daily-plans/{YYYY-MM-DD}` | Update objective, mood, notes, reflection |
| Tasks | `GET /api/tasks?q=...&category=...` | Search & filter tasks across 2027 |
| Tasks | `POST /api/tasks` | Create task & recalculate attendance |
| Tasks | `PATCH /api/tasks/{id}` | Update task details & preserve timestamps |
| Tasks | `POST /api/tasks/{id}/toggle` | Toggle complete & recalculate attendance |
| Tasks | `DELETE /api/tasks/{id}` | Delete task & recalculate attendance |
| Attendance | `GET /api/attendance?year=2027` | Full year summary, streaks & records |
| Attendance | `GET /api/attendance/{YYYY-MM-DD}` | Detailed attendance + tasks for one day |
| Attendance | `POST /api/attendance/recalculate/{date}` | Force recalculation of one date |
| Weekly | `GET /api/weekly` | List all 52 weeks |
| Weekly | `GET /api/weekly/{1..52}` | 7-day report, targets & review |
| Weekly | `PUT /api/weekly/{1..52}` | Save weekly targets, wins & reflection |
| Monthly | `GET /api/monthly` | List all 12 monthly reports |
| Monthly | `GET /api/monthly/{1..12}` | Single month milestones, metrics & review |
| Monthly | `PUT /api/monthly/{1..12}` | Save monthly review |
| Projects | `GET /api/projects?status=...` | List projects with optional status filter |
| Projects | `POST /api/projects` | Create project |
| Projects | `PATCH /api/projects/{id}` | Update project (sets `completed_date` when Completed) |
| Projects | `DELETE /api/projects/{id}` | Delete project |
| Study Sessions | `GET /api/study-sessions` | List recorded study sessions |
| Study Sessions | `GET /api/study-sessions/summary` | Daily/weekly/monthly/yearly totals & chart series |
| Study Sessions | `POST /api/study-sessions` | Log study session (never auto-completes tasks) |
| Study Sessions | `PATCH /api/study-sessions/{id}` | Update study session |
| Study Sessions | `DELETE /api/study-sessions/{id}` | Delete study session |
| Analytics | `GET /api/analytics?date_from=...&date_to=...` | Full analytics dataset |
| Analytics | `GET /api/analytics/export/attendance.csv` | Download attendance CSV |
| Analytics | `GET /api/analytics/export/tasks.csv` | Download daily tasks CSV |
| Settings | `GET /api/settings` | Settings bundle, DB info & backups list |
| Settings | `PUT /api/settings` | Persist settings updates |
| Settings | `POST /api/settings/backup` | Create SQLite online backup |
| Settings | `POST /api/settings/export-json` | Export all 11 tables to JSON |
| Settings | `GET /api/settings/backups/{filename}` | Download backup archive |
| Settings | `POST /api/settings/reseed-missing-days` | Safely verify all 365 daily plans exist |
