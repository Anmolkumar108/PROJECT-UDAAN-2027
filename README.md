# UDAAN 2027 — My Developer Journey Tracker

> **"365 Days. One Mission. One Transformation."**

A complete, local-first personal web application designed to manage your entire 2027 journey toward becoming an internship/job-ready **Python Full Stack Developer**.

---

## Key Features

- **Live Dashboard** — Day counter (`X / 365`), days remaining, real DB attendance percentage, current & longest streaks, total study hours, roadmap completion ring, today's mission tasks, quick-add task, reflection journal, upcoming milestones & recent activity.
- **Daily Goals (Jan 1 – Dec 31, 2027)** — All 365 individual daily plans pre-seeded with roadmap-aligned objectives and tasks (never auto-completed). Full CRUD, category filters, priorities, required/optional flags, estimated vs actual minutes, mood, notes & reflection.
- **Automatic Attendance System** — Dedicated service calculating `PRESENT`, `PARTIAL`, `ABSENT`, `PENDING` (today while open), and `UPCOMING` from required task completion. Preserves historical `completed_at` timestamps and includes an interactive **365-day yearly calendar heatmap**.
- **Complete 12-Month 2027 Roadmap** — Tailored to your exact starting point (**most Python fundamentals already completed, ~2–3 OOP classes remaining**):
  1. January — Python Completion and Revision
  2. February — DSA and Logic Building
  3. March — SQL and Database
  4. April — FastAPI Fundamentals
  5. May — Advanced Backend
  6. June — Backend Projects
  7. July — Frontend Development
  8. August — React
  9. September — Full Stack Development
  10. October — Projects and Portfolio
  11. November — Interview Preparation
  12. December — Career Preparation
- **Weekly Planner (52 Weeks)** — 7-day execution grid, weekly targets checklist, study hours, attendance summary, self-rating & reflection report.
- **Monthly Goals** — Monthly milestones, topics checklist, logged vs target hours, attendance stats & monthly reflection.
- **Projects Tracker** — Manage Planned, In Progress, and Completed portfolio builds with tech stacks, dates, GitHub links, live demo URLs, and featured flags.
- **Learning Hours Tracker** — Deep-work session logger with category breakdown, 14-day Chart.js bar/line graph vs your **6-hour daily target** (goal only — never auto-completes tasks or determines attendance).
- **Analytics & Reports** — 6 interactive Chart.js charts (yearly attendance doughnut, monthly stacked bar, weekly study hours, daily task completion trend, roadmap phase completion, monthly performance comparison), date-range filters, category progress table, and **CSV exports** for attendance and tasks.
- **Settings & Data Safety** — Local SQLite database metadata, customizable preferences, browser notification reminder permissions, **one-click SQLite online backup**, **full JSON export**, backup downloads, and safe re-verification of 365 days.

---

## Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, FastAPI, SQLAlchemy 2.x, Pydantic v2, Alembic |
| Database | SQLite (WAL mode + FK enforcement, `Asia/Kolkata` local dates) |
| Frontend | HTML5, CSS3 (custom dark emerald design system), Vanilla JS (ES Modules), Fetch API, Chart.js |
| Testing | Pytest + FastAPI TestClient |

---

## Quick Start (Local Windows / macOS / Linux)

### 1. Activate Virtual Environment

```powershell
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
```

If setting up fresh on another machine:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend\requirements.txt
```

### 2. Optional Environment Configuration

```powershell
Copy-Item .env.example .env
```

### 3. Run Database Migrations (Alembic)

```powershell
cd backend
alembic upgrade head
cd ..
```

### 4. Start the Application

```powershell
python run.py
```

Open in your browser:
- **App Dashboard:** http://127.0.0.1:8000
- **Interactive API Docs (Swagger):** http://127.0.0.1:8000/api/docs
- **ReDoc:** http://127.0.0.1:8000/api/redoc

> On first launch, the backend automatically and idempotently initializes all 12 phases, 52 weeks, 128 roadmap topics/milestones, 365 daily plans, 1,462 tasks (all unchecked!), and 365 attendance records.

### 5. Run Tests

```powershell
.\.venv\Scripts\pytest.exe backend\tests -v
```

---

## Project Structure

```
PROJECT UDAAN 2027/
├── backend/
│   ├── alembic/                 # Alembic migration environment & 001_initial_schema
│   ├── alembic.ini
│   ├── app/
│   │   ├── core/                # config, constants, timezone (Asia/Kolkata), exceptions
│   │   ├── database/            # SQLAlchemy 2.x Base, TimestampMixin, SessionLocal
│   │   ├── models/              # 11 normalized ORM models
│   │   ├── schemas/             # Pydantic v2 request/response models
│   │   ├── services/            # attendance, dashboard, roadmap, review, analytics, backup, seed
│   │   ├── routers/             # 12 organized FastAPI router groups
│   │   └── main.py              # FastAPI app, lifespan seeding, static frontend mount
│   ├── tests/                   # 17 Pytest unit & integration tests
│   └── requirements.txt
├── frontend/
│   ├── index.html               # Dark responsive SPA shell
│   ├── css/                     # styles.css & components.css
│   ├── js/                      # api.js, utils.js, charts.js, app.js + 10 views/
│   ├── pages/
│   └── assets/logo.svg
├── data/                        # Local SQLite database (gitignored)
├── backups/                     # SQLite backups & JSON exports (gitignored)
├── docs/                        # ARCHITECTURE.md & API_GUIDE.md
├── .env.example
├── .gitignore
├── run.py
└── README.md
```

---

## Attendance Calculation Rules

- **PRESENT (Green):** All required tasks for the day are completed (`required_total > 0`).
- **PARTIAL (Yellow):** Some (but not all) required tasks are completed.
- **ABSENT (Red):** Day has ended (`date < today IST`) with zero required tasks completed (or no plan/required tasks).
- **PENDING / In Progress (Blue):** Today while the day is still open and zero required tasks are completed yet.
- **UPCOMING (Grey):** Future dates (`date > today IST`). Excluded from attendance percentage denominator.
- Recording study hours updates study totals only — it **never** marks tasks complete automatically.
