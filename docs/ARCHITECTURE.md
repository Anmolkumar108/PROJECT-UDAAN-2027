# UDAAN 2027 — Architecture Overview

## Layered Architecture

```
Browser (HTML5 / CSS3 / Vanilla JS ES Modules / Chart.js)
        │  Fetch API (JSON / CSV)
        ▼
FastAPI Routers (12 modular groups under /api/*)
        │  Pydantic v2 Validation
        ▼
Service Layer (attendance, dashboard, roadmap, review, analytics, backup, seed)
        │  SQLAlchemy 2.x ORM Sessions
        ▼
SQLite Database (data/udaan_2027.db, WAL mode, FK enforcement)
```

## Database Schema (11 Core Tables)

1. `roadmap_phases` — 12 monthly phases for 2027 (`UNIQUE(year, month_number)`).
2. `roadmap_weeks` — 52 weekly milestones mapped cleanly across Jan 1 – Dec 31, 2027.
3. `roadmap_topics` — Individual learning items and ★ milestones linked to phases and weeks.
4. `daily_plans` — One unique plan per date (`UNIQUE(plan_date)`), storing objective, mood, notes, reflection.
5. `daily_tasks` — Actionable tasks linked to a `DailyPlan` (`CASCADE` delete), with `is_required`, `is_completed`, `completed_at`, estimated & actual minutes.
6. `attendance_records` — Materialized daily attendance state (`UNIQUE(record_date)`) preserving `first_completed_at` and `last_completed_at`.
7. `study_sessions` — Time-windowed focus sessions (`started_at`, `ended_at`, `duration_minutes`).
8. `projects` — Portfolio & learning project records (`Planned`, `In Progress`, `Completed`).
9. `weekly_reviews` — Weekly objectives, JSON targets checklist, wins, challenges, reflection, rating.
10. `monthly_reviews` — Monthly objectives summary, wins, challenges, reflection, rating.
11. `app_settings` — Flexible key-value store for user preferences, daily target hours, reminders, and tagline.

## Timezone Handling

All dates and timestamps use `Asia/Kolkata` (`IST`, UTC+05:30). Naive datetimes stored in SQLite represent local IST wall time so SQLite's tz-stripping cannot shift day boundaries around midnight. API helpers emit explicit `+05:30` offsets where appropriate.

## Attendance Service Guarantees

- Centralized in `backend/app/services/attendance_service.py`.
- Triggered automatically whenever a task is created, toggled, updated, deleted, or a study session changes.
- Preserves existing `completed_at` timestamps on tasks when unrelated fields are edited.
- Excludes `UPCOMING` future days and uncompleted `PENDING` today from the eligible-days denominator.
