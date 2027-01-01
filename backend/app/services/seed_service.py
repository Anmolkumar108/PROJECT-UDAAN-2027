"""Idempotent database seed service for UDAAN 2027.

Creates:
- Default application settings
- Complete 12-month 2027 Python Full Stack Developer roadmap tailored to the user's
  actual status (most Python fundamentals already completed; ~2-3 OOP classes remaining)
- 52 weekly milestones aligned across Jan 1 - Dec 31, 2027
- Structured topics & milestones for every phase
- 365 individualized DailyPlan records with sensible, roadmap-aligned DailyTask records
  (NEVER marked completed automatically!)
- 365 AttendanceRecord records initialized faithfully via attendance_service
- Starter WeeklyReview and MonthlyReview shells
"""

from datetime import date, timedelta
from typing import Dict, List, Tuple

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.constants import DEFAULT_SETTINGS
from app.core.timezone import day_of_year_2027, today_ist, week_date_range, week_number_for_date
from app.models.daily import DailyPlan, DailyTask
from app.models.review import MonthlyReview, WeeklyReview
from app.models.roadmap import RoadmapPhase, RoadmapTopic, RoadmapWeek
from app.models.settings import AppSettings
from app.services.attendance_service import sync_attendance_for_year


# -----------------------------------------------------------------------------
# Complete 12-Month 2027 Roadmap Definition
# -----------------------------------------------------------------------------

PHASES_DATA: List[dict] = [
    {
        "month": 1,
        "title": "Python Completion and Revision",
        "subtitle": "Finish remaining OOP classes & solidify core Python mastery",
        "description": (
            "You already know most Python fundamentals with only 2-3 OOP classes remaining. "
            "Finish those OOP classes first, then deepen encapsulation, inheritance, polymorphism, "
            "abstraction, functions/modules, exceptions, file handling, collections, and ship Python mini projects."
        ),
        "target_hours": 165.0,
        "accent_color": "#10b981",
        "topics": [
            ("Complete remaining Python OOP classes (2-3 classes)", "OOP", True, 6.0),
            ("Revise Encapsulation & properties (@property)", "OOP", False, 3.0),
            ("Revise Inheritance, super() & method resolution order", "OOP", False, 4.0),
            ("Revise Polymorphism & duck typing", "OOP", False, 3.0),
            ("Revise Abstraction & abc module (ABC, abstractmethod)", "OOP", True, 3.5),
            ("Functions, *args/**kwargs, closures & decorators revision", "Python", False, 4.5),
            ("Modules, packages & virtual environments revision", "Python", False, 3.0),
            ("Exception handling & custom exception classes", "Python", False, 3.0),
            ("File handling (text, JSON, CSV, context managers)", "Python", False, 4.0),
            ("Python collections (list, dict, set, tuple, defaultdict, Counter)", "Python", False, 4.0),
            ("Comprehensions, generators & iterators practice", "Python", False, 3.5),
            ("Python CLI Mini Project 1: Expense Tracker with JSON/CSV", "Projects", True, 8.0),
            ("Python CLI Mini Project 2: OOP Library Management System", "Projects", True, 10.0),
            ("Full Python revision & coding challenge sprint", "Revision", True, 6.0),
        ],
    },
    {
        "month": 2,
        "title": "DSA and Logic Building",
        "subtitle": "Algorithmic thinking, core data structures & daily LeetCode",
        "description": (
            "Build strong problem-solving intuition using Python: Big-O complexity, arrays, strings, "
            "searching, sorting, hashing, two pointers, sliding window, and structured LeetCode practice."
        ),
        "target_hours": 160.0,
        "accent_color": "#14b8a6",
        "topics": [
            ("Time complexity (Big-O, best/average/worst cases)", "DSA", False, 4.0),
            ("Space complexity & trade-off analysis", "DSA", False, 3.0),
            ("Arrays & dynamic array patterns", "DSA", False, 6.0),
            ("Two pointers & sliding window techniques", "DSA", True, 6.0),
            ("Strings manipulation & pattern problems", "DSA", False, 6.0),
            ("Linear & binary search + search space problems", "DSA", False, 5.0),
            ("Sorting algorithms (bubble, insertion, merge, quick, Timsort)", "DSA", False, 6.0),
            ("Hashing, hash maps, sets & frequency counting", "DSA", True, 6.0),
            ("Prefix sums & interval patterns", "DSA", False, 4.0),
            ("Stacks & queues problem solving", "DSA", False, 5.0),
            ("Recursion fundamentals & logic drills", "DSA", False, 5.0),
            ("LeetCode Milestone: Solve 40+ Easy & Medium problems", "DSA", True, 20.0),
        ],
    },
    {
        "month": 3,
        "title": "SQL and Database",
        "subtitle": "Relational design, PostgreSQL & Python DB integration",
        "description": (
            "Master relational modeling, CRUD queries, filtering, aggregations, complex joins, "
            "subqueries, indexes, PostgreSQL administration basics, and Python database integration."
        ),
        "target_hours": 155.0,
        "accent_color": "#06b6d4",
        "topics": [
            ("SQL fundamentals & relational database concepts", "SQL", False, 4.0),
            ("Database design, normalization (1NF-3NF) & ER diagrams", "SQL", True, 6.0),
            ("CRUD operations (CREATE, INSERT, UPDATE, DELETE)", "SQL", False, 4.0),
            ("SELECT, WHERE, DISTINCT, LIKE & ORDER BY", "SQL", False, 4.0),
            ("Aggregate functions, GROUP BY & HAVING", "SQL", False, 4.5),
            ("INNER, LEFT, RIGHT, FULL & SELF Joins", "SQL", True, 7.0),
            ("Subqueries, CTEs (WITH clauses) & CASE expressions", "SQL", False, 5.5),
            ("Indexes, constraints, foreign keys & transactions (ACID)", "SQL", False, 5.0),
            ("PostgreSQL installation, psql & pgAdmin basics", "SQL", False, 4.0),
            ("Window functions introduction (ROW_NUMBER, RANK)", "SQL", False, 4.0),
            ("Python database integration (sqlite3 & psycopg)", "Backend", True, 6.0),
            ("Database Design Milestone: E-commerce / LMS Schema Project", "Projects", True, 8.0),
        ],
    },
    {
        "month": 4,
        "title": "FastAPI Fundamentals",
        "subtitle": "Modern async Python APIs, Pydantic & OpenAPI docs",
        "description": (
            "Transition from scripts to production-grade API design with FastAPI: HTTP semantics, "
            "clean folder architecture, routing, Pydantic validation, dependency injection, and Swagger docs."
        ),
        "target_hours": 160.0,
        "accent_color": "#22c55e",
        "topics": [
            ("FastAPI introduction, ASGI & Uvicorn setup", "FastAPI", False, 3.0),
            ("Modular FastAPI project structure & routers", "FastAPI", False, 4.0),
            ("HTTP methods & status codes mastery", "Backend", False, 3.0),
            ("GET, POST, PUT, PATCH & DELETE endpoints", "FastAPI", True, 5.0),
            ("Path parameters & validation rules", "FastAPI", False, 3.5),
            ("Query parameters, filtering & pagination", "FastAPI", False, 4.0),
            ("Request bodies & nested Pydantic models", "FastAPI", False, 5.0),
            ("Response models, serialization & schema separation", "FastAPI", True, 4.5),
            ("Dependency injection (Depends) patterns", "FastAPI", True, 5.0),
            ("Exception handling & custom HTTPException responses", "FastAPI", False, 4.0),
            ("Swagger UI, ReDoc & OpenAPI schema customization", "FastAPI", False, 3.0),
            ("FastAPI Mini Project: Task Manager REST API", "Projects", True, 10.0),
        ],
    },
    {
        "month": 5,
        "title": "Advanced Backend",
        "subtitle": "SQLAlchemy 2.x, JWT auth, testing & Alembic migrations",
        "description": (
            "Level up to production backend engineering: ORM relationships, secure authentication "
            "with hashed passwords and JWTs, middleware, error handling, Pytest API tests, and Alembic."
        ),
        "target_hours": 170.0,
        "accent_color": "#10b981",
        "topics": [
            ("SQLAlchemy 2.x declarative models & sessions", "Backend", True, 6.0),
            ("One-to-One, One-to-Many & Many-to-Many relationships", "Backend", False, 6.0),
            ("Authentication vs Authorization fundamentals", "Backend", False, 3.5),
            ("Password hashing with bcrypt / Argon2", "Backend", False, 4.0),
            ("JWT access & refresh token flows", "FastAPI", True, 6.5),
            ("Role-based access control (RBAC) dependencies", "FastAPI", False, 4.5),
            ("CORS, logging & custom FastAPI middleware", "FastAPI", False, 4.0),
            ("Centralized error handling & structured JSON errors", "Backend", False, 4.0),
            ("Automated API testing with Pytest & TestClient", "Backend", True, 7.0),
            ("Alembic database migrations & schema versioning", "Backend", True, 5.0),
            ("Environment variables, secrets hygiene & pydantic-settings", "Backend", False, 3.0),
        ],
    },
    {
        "month": 6,
        "title": "Backend Projects",
        "subtitle": "Ship complete, tested, deployed backend REST APIs",
        "description": (
            "Consolidate backend mastery by building real-world REST APIs with authentication, "
            "PostgreSQL/SQLite persistence, test coverage, documentation, and deployment fundamentals."
        ),
        "target_hours": 170.0,
        "accent_color": "#059669",
        "topics": [
            ("Design architecture & API specs for Backend Capstone", "Projects", False, 4.0),
            ("Build full REST API CRUD application with filtering/search", "Projects", True, 12.0),
            ("Build Authentication & Authorization service (JWT + RBAC)", "Projects", True, 12.0),
            ("PostgreSQL / SQLAlchemy integration & Alembic migrations", "Backend", False, 8.0),
            ("Write comprehensive Pytest test suite (unit + integration)", "Backend", True, 10.0),
            ("Professional OpenAPI docs & Postman collection", "FastAPI", False, 4.0),
            ("Docker basics & Dockerfile for FastAPI app", "Backend", False, 6.0),
            ("Deployment fundamentals (Render / Railway / VPS + env vars)", "Projects", True, 8.0),
            ("Mid-year backend code review & refactoring sprint", "Revision", False, 6.0),
        ],
    },
    {
        "month": 7,
        "title": "Frontend Development",
        "subtitle": "Semantic HTML5, modern CSS layouts & Vanilla JavaScript",
        "description": (
            "Build strong browser fundamentals before React: semantic HTML, Flexbox, CSS Grid, "
            "responsive design, ES6+ JavaScript, DOM manipulation, events, Fetch API, and validation."
        ),
        "target_hours": 160.0,
        "accent_color": "#38bdf8",
        "topics": [
            ("Semantic HTML5, forms, tables & accessibility revision", "HTML", False, 4.0),
            ("CSS box model, selectors, specificity & variables", "CSS", False, 5.0),
            ("Flexbox mastery for modern UI layouts", "CSS", True, 5.0),
            ("CSS Grid for dashboards & multi-column layouts", "CSS", True, 5.0),
            ("Responsive design, media queries & mobile-first CSS", "CSS", False, 5.0),
            ("JavaScript ES6+ fundamentals (scope, closures, arrays, modules)", "JavaScript", False, 8.0),
            ("DOM selection, traversal & dynamic rendering", "JavaScript", False, 6.0),
            ("Event listeners, delegation & async/await promises", "JavaScript", True, 6.0),
            ("Fetch API & consuming FastAPI backend endpoints", "JavaScript", True, 6.0),
            ("Client-side form validation & UX error feedback", "JavaScript", False, 4.0),
            ("Frontend Mini Project: Responsive Dashboard UI + API", "Projects", True, 12.0),
        ],
    },
    {
        "month": 8,
        "title": "React",
        "subtitle": "Component architecture, hooks, routing & API integration",
        "description": (
            "Master modern React with Vite: reusable components, props, state, hooks, client-side "
            "routing, controlled forms, API data fetching, and clean component organization."
        ),
        "target_hours": 165.0,
        "accent_color": "#0ea5e9",
        "topics": [
            ("React fundamentals, Vite setup & JSX thinking", "React", False, 4.0),
            ("Reusable functional components & composition", "React", False, 5.0),
            ("Props, conditional rendering & list keys", "React", False, 4.5),
            ("State management with useState & lifting state", "React", True, 6.0),
            ("Side effects & data fetching with useEffect", "React", False, 5.5),
            ("Context API, useReducer & custom hooks", "React", True, 6.5),
            ("React Router (routes, nested layouts, protected routes)", "React", True, 6.0),
            ("REST API integration (fetch/Axios, loading & error states)", "React", False, 6.0),
            ("Forms handling & validation in React", "React", False, 5.0),
            ("Clean component folder architecture & styling patterns", "React", False, 4.0),
            ("React Mini Project: Job Application Tracker UI", "Projects", True, 14.0),
        ],
    },
    {
        "month": 9,
        "title": "Full Stack Development",
        "subtitle": "Connect React frontend seamlessly to FastAPI backend",
        "description": (
            "Combine React, FastAPI, PostgreSQL/SQLAlchemy, and JWT authentication into cohesive, "
            "production-style full-stack workflows with end-to-end error handling."
        ),
        "target_hours": 175.0,
        "accent_color": "#10b981",
        "topics": [
            ("Full-stack system architecture & API contract design", "Projects", False, 5.0),
            ("React + FastAPI local integration & CORS configuration", "Backend", False, 4.0),
            ("Full-stack JWT auth integration & protected routes", "React", True, 8.0),
            ("Database integration & real-time state refresh patterns", "Backend", False, 6.0),
            ("Complete CRUD workflows across frontend & backend", "Projects", True, 10.0),
            ("Global error handling, toasts & optimistic UI updates", "React", False, 5.0),
            ("Pagination, search, sorting & filter wiring", "FastAPI", False, 5.0),
            ("File uploads & static assets handling", "Backend", False, 5.0),
            ("Full-Stack Milestone: Ship Integrated App v1.0", "Projects", True, 16.0),
        ],
    },
    {
        "month": 10,
        "title": "Projects and Portfolio",
        "subtitle": "Flagship full-stack project, GitHub polish & live deployment",
        "description": (
            "Build a standout flagship full-stack project, upgrade earlier projects, write crisp "
            "GitHub READMEs with screenshots, deploy live apps, and publish your developer portfolio website."
        ),
        "target_hours": 175.0,
        "accent_color": "#34d399",
        "topics": [
            ("Architect & scope Flagship Full-Stack Capstone Project", "Projects", False, 6.0),
            ("Build Flagship backend (FastAPI + SQLAlchemy + Auth + Tests)", "Projects", True, 24.0),
            ("Build Flagship frontend (React + Responsive UI + Charts)", "Projects", True, 24.0),
            ("Polish & refactor top 2 existing projects", "Projects", False, 10.0),
            ("Audit GitHub repositories, commits & clean git history", "Projects", False, 4.0),
            ("Write professional READMEs with architecture & screenshots", "Projects", True, 6.0),
            ("Deploy backend, database & frontend live", "Projects", True, 10.0),
            ("Build & deploy personal developer portfolio website", "Projects", True, 14.0),
        ],
    },
    {
        "month": 11,
        "title": "Interview Preparation",
        "subtitle": "Technical depth, DSA revision, mocks & English fluency",
        "description": (
            "Prepare systematically for technical interviews: Python internals, OOP scenarios, SQL queries, "
            "FastAPI/backend architecture, DSA patterns revision, mock interviews, and English communication."
        ),
        "target_hours": 165.0,
        "accent_color": "#a78bfa",
        "topics": [
            ("Python interview Q&A (memory, GIL, decorators, generators)", "Interview Preparation", True, 8.0),
            ("OOP interview Q&A & real-world design scenarios", "OOP", False, 6.0),
            ("SQL interview Q&A (joins, indexes, transactions, tricky queries)", "SQL", True, 8.0),
            ("FastAPI & REST API interview preparation", "FastAPI", False, 6.0),
            ("Backend architecture & auth concepts revision", "Backend", False, 6.0),
            ("React & JavaScript interview questions", "React", False, 7.0),
            ("DSA revision: top 50 patterns & timed problems", "DSA", True, 14.0),
            ("Project deep-dive storytelling (architecture, trade-offs)", "Interview Preparation", True, 6.0),
            ("Mock technical interviews (3+ full sessions)", "Interview Preparation", True, 9.0),
            ("English technical communication & behavioral STAR answers", "English", True, 10.0),
        ],
    },
    {
        "month": 12,
        "title": "Career Preparation",
        "subtitle": "Resume, LinkedIn, applications, interviews & gap closure",
        "description": (
            "Convert 12 months of disciplined execution into internships and job offers: ATS-friendly "
            "resume, optimized LinkedIn/GitHub, daily applications, interview practice, and gap closure."
        ),
        "target_hours": 150.0,
        "accent_color": "#f59e0b",
        "topics": [
            ("Build ATS-friendly Python Full Stack Developer resume", "Interview Preparation", True, 6.0),
            ("Optimize LinkedIn profile, headline, projects & networking", "Interview Preparation", False, 4.0),
            ("Final GitHub profile README & pinned repositories review", "Projects", False, 4.0),
            ("Curate target company list & internship tracker", "Interview Preparation", False, 4.0),
            ("Daily internship & entry-level job application sprint", "Interview Preparation", True, 16.0),
            ("Cold outreach & referral messaging practice", "English", False, 5.0),
            ("Live coding & system fundamentals interview practice", "Interview Preparation", True, 10.0),
            ("Core technical revision & mock HR rounds", "Revision", False, 8.0),
            ("Final gap analysis & 2028 growth roadmap", "Revision", True, 5.0),
        ],
    },
]


# Weekly milestone titles mapped per month (used to label all 52 weeks clearly)
WEEK_TEMPLATES_BY_MONTH: Dict[int, List[Tuple[str, str]]] = {
    1: [
        ("Finish Remaining Python OOP Classes", "Complete the final 2-3 OOP classes and revise encapsulation & inheritance."),
        ("Polymorphism, Abstraction & Core Functions", "Master polymorphism, ABCs, decorators, modules & packages."),
        ("Exceptions, File Handling & Collections", "Build fluency in custom exceptions, JSON/CSV I/O, and collections."),
        ("Python Mini Projects & Revision", "Ship OOP mini projects and complete full Python revision sprint."),
        ("Python Consolidation & DSA Bridge", "Polish mini projects, review weak areas, and preview Big-O complexity."),
    ],
    2: [
        ("Complexity & Array Foundations", "Master Big-O time/space complexity and core array manipulation patterns."),
        ("Strings & Two-Pointer Patterns", "Solve string algorithms, two pointers, and sliding window problems."),
        ("Searching & Sorting Mastery", "Implement binary search, merge/quick sort and solve search-space problems."),
        ("Hashing, Stacks & LeetCode Sprint", "Master hash maps, sets, stacks/queues and cross 40+ solved problems."),
        ("DSA Review & SQL Bridge", "Revise tricky DSA patterns and prepare PostgreSQL environment."),
    ],
    3: [
        ("SQL Fundamentals & Database Design", "Master relational concepts, normalization (1NF-3NF) and CRUD queries."),
        ("Filtering, Grouping & Aggregations", "Master WHERE, ORDER BY, GROUP BY, HAVING and analytical aggregates."),
        ("Joins, Subqueries & CTEs", "Write complex multi-table joins, subqueries, CTEs and CASE queries."),
        ("PostgreSQL & Python Integration", "Practice PostgreSQL, indexes, ACID transactions and Python DB drivers."),
        ("DB Schema Capstone & FastAPI Bridge", "Finish schema design mini project and preview FastAPI basics."),
    ],
    4: [
        ("FastAPI Setup & HTTP Foundations", "Build modular FastAPI structure and implement all HTTP verbs."),
        ("Parameters & Pydantic Validation", "Master path/query params, request bodies, nested Pydantic schemas."),
        ("Response Models & Dependency Injection", "Separate schemas cleanly and leverage Depends() patterns."),
        ("Error Handling, Swagger & Mini API", "Build custom errors, polish OpenAPI docs, and ship Task Manager API."),
        ("FastAPI Review & ORM Bridge", "Refine Task Manager API and prepare SQLAlchemy 2.x setup."),
    ],
    5: [
        ("SQLAlchemy 2.x & Relationships", "Model normalized SQLAlchemy 2.x tables and entity relationships."),
        ("Authentication, Hashing & JWT", "Implement bcrypt password hashing, JWT access/refresh auth and RBAC."),
        ("Middleware & Error Architecture", "Add CORS, request logging, middleware, and centralized error responses."),
        ("Pytest Testing & Alembic Migrations", "Write automated API tests and version schemas cleanly with Alembic."),
        ("Advanced Backend Review", "Refactor backend template and plan June backend capstone APIs."),
    ],
    6: [
        ("Backend Capstone Architecture & CRUD", "Design specs and build core CRUD endpoints with pagination & search."),
        ("Authentication & DB Integration", "Wire JWT auth, RBAC, PostgreSQL/SQLAlchemy and Alembic migrations."),
        ("Testing & API Documentation", "Reach solid Pytest coverage and craft clear OpenAPI/Postman docs."),
        ("Docker & Deployment Fundamentals", "Containerize and deploy backend API with environment config."),
        ("Mid-Year Backend Review", "Audit code quality, update GitHub READMEs, and transition to frontend."),
    ],
    7: [
        ("HTML5 & CSS Foundations", "Revise semantic HTML5, box model, Flexbox and CSS Grid layouts."),
        ("Responsive Design & JS Core", "Build mobile-first layouts and master ES6+ JavaScript fundamentals."),
        ("DOM, Events & Async JavaScript", "Master DOM updates, event delegation, promises and async/await."),
        ("Fetch API, Forms & Mini Project", "Connect frontend to FastAPI via Fetch API with form validation."),
        ("Frontend Polish & React Bridge", "Refine responsive mini project and inspect React + Vite setup."),
    ],
    8: [
        ("React Basics, Components & Props", "Master JSX, reusable functional components, props and list rendering."),
        ("State, Effects & Custom Hooks", "Build interactive UIs with useState, useEffect, Context and custom hooks."),
        ("React Router & API Integration", "Implement nested/protected routes and live REST API data flows."),
        ("Forms, Structure & React Project", "Build controlled forms and ship React Job Application Tracker UI."),
        ("React Review & Full-Stack Bridge", "Polish React project and design September full-stack integration."),
    ],
    9: [
        ("Full-Stack Architecture & Auth Wiring", "Connect React frontend to FastAPI backend with CORS and JWT auth."),
        ("Database-Backed CRUD Workflows", "Wire create/read/update/delete flows with clean UI state refresh."),
        ("Search, Filters & Error UX", "Add pagination, filters, global error toasts and form feedback."),
        ("Full-Stack Integrated App v1.0", "Complete, test, and verify full-stack application end to end."),
        ("Full-Stack Cleanup & Flagship Prep", "Document lessons learned and plan October flagship portfolio build."),
    ],
    10: [
        ("Flagship Capstone: Backend Core", "Architect and implement flagship FastAPI backend, ORM and auth."),
        ("Flagship Capstone: Frontend Core", "Build responsive React frontend, charts, navigation and forms."),
        ("Polish Existing Projects & GitHub", "Upgrade earlier projects, clean commits and write stellar READMEs."),
        ("Deployment & Portfolio Website", "Deploy live apps and launch personal developer portfolio website."),
        ("Portfolio Audit & Interview Bridge", "Verify all live links, screenshots, and kick off interview prep."),
    ],
    11: [
        ("Python & OOP Interview Mastery", "Drill Python internals, OOP scenarios and tricky coding questions."),
        ("SQL, FastAPI & Backend Q&A", "Master SQL query challenges, API design and auth architecture Q&A."),
        ("React, JS & DSA Revision Sprint", "Revise frontend questions and top 50 DSA interview patterns."),
        ("Mock Interviews & English Fluency", "Run full mock technical interviews and sharpen English explanations."),
        ("Interview Polish & Career Bridge", "Close weak spots identified in mocks and finalize resume draft."),
    ],
    12: [
        ("Resume, LinkedIn & GitHub Audit", "Craft ATS-ready resume, polish LinkedIn and finalize pinned repos."),
        ("Internship & Job Application Sprint 1", "Apply strategically daily and send personalized outreach messages."),
        ("Applications Sprint 2 & Live Coding", "Keep application pipeline moving and practice live coding rounds."),
        ("Interviews, Revision & Gap Analysis", "Complete mock HR/tech rounds and map 2028 continuous growth plan."),
        ("Year-End Review & UDAAN Completion", "Celebrate 365 days of transformation and archive full 2027 report."),
    ],
}


# Focused daily topic rotation templates per month (ensures realistic, non-random daily tasks)
MONTH_DAILY_CURRICULUM: Dict[int, List[Tuple[str, str, str, int]]] = {
    # (task_title_template, category, priority, est_minutes)
    1: [
        ("Finish/revise Python OOP class concepts & write clean examples", "OOP", "Critical", 90),
        ("Revise Python core module & practice coding exercises", "Python", "High", 75),
        ("Implement OOP/file-handling practice problem or mini project step", "Projects", "High", 90),
        ("English technical explanation practice (10-15 min speaking/notes)", "English", "Medium", 30),
    ],
    2: [
        ("Study DSA pattern concept & dry-run complexity analysis", "DSA", "Critical", 75),
        ("Solve 2-3 LeetCode problems (explain approach in comments)", "DSA", "High", 120),
        ("Revise previously solved problem & optimize time/space", "Revision", "High", 45),
        ("English problem-explanation walkthrough practice", "English", "Medium", 30),
    ],
    3: [
        ("Study SQL/PostgreSQL concept & write hands-on queries", "SQL", "Critical", 90),
        ("Practice joins, aggregations, or schema design exercises", "SQL", "High", 90),
        ("Connect Python script to DB and test CRUD operations", "Backend", "High", 60),
        ("English database-concept summary practice", "English", "Medium", 30),
    ],
    4: [
        ("Build FastAPI endpoint & validate with Pydantic models", "FastAPI", "Critical", 90),
        ("Practice HTTP methods, status codes & dependency injection", "Backend", "High", 75),
        ("Test API routes via Swagger UI & refactor clean structure", "FastAPI", "High", 60),
        ("English API-design explanation practice", "English", "Medium", 30),
    ],
    5: [
        ("Implement SQLAlchemy 2.x model, relationship or Alembic migration", "Backend", "Critical", 90),
        ("Practice JWT auth, password hashing or FastAPI middleware", "FastAPI", "High", 90),
        ("Write Pytest unit/integration tests for backend route", "Backend", "High", 60),
        ("English backend architecture revision note", "English", "Medium", 30),
    ],
    6: [
        ("Develop feature milestone for backend REST API project", "Projects", "Critical", 120),
        ("Write tests, validate edge cases & update API docs", "Backend", "High", 75),
        ("Practice Git workflow, Docker or deployment steps", "Backend", "High", 60),
        ("English project walkthrough practice", "English", "Medium", 30),
    ],
    7: [
        ("Build semantic HTML5 & responsive CSS layout component", "CSS", "High", 75),
        ("Practice JavaScript ES6+, DOM manipulation or events", "JavaScript", "Critical", 90),
        ("Integrate Fetch API with backend & validate forms", "JavaScript", "High", 75),
        ("English UI/UX walkthrough notes", "English", "Medium", 30),
    ],
    8: [
        ("Build reusable React component with clean props/state", "React", "Critical", 90),
        ("Practice React hooks, routing or form validation", "React", "High", 90),
        ("Integrate REST API call with loading & error states", "React", "High", 75),
        ("English React concept explanation practice", "English", "Medium", 30),
    ],
    9: [
        ("Build full-stack feature wiring React UI to FastAPI API", "Projects", "Critical", 120),
        ("Verify auth, DB persistence & error handling end-to-end", "Backend", "High", 75),
        ("Refine responsive UX, filters or pagination workflow", "React", "High", 60),
        ("English full-stack architecture explanation", "English", "Medium", 30),
    ],
    10: [
        ("Ship milestone on flagship full-stack portfolio project", "Projects", "Critical", 150),
        ("Refactor code, polish UI & write README documentation", "Projects", "High", 75),
        ("Verify deployment, environment config & GitHub history", "Backend", "High", 45),
        ("English project pitch & demo script practice", "English", "Medium", 30),
    ],
    11: [
        ("Study & answer technical interview questions (Python/SQL/API)", "Interview Preparation", "Critical", 90),
        ("Timed DSA pattern revision & live dry-run practice", "DSA", "High", 75),
        ("Project deep-dive or mock interview session", "Interview Preparation", "High", 60),
        ("English STAR behavioral answer speaking practice", "English", "Medium", 30),
    ],
    12: [
        ("Submit targeted internship/job applications & track follow-ups", "Interview Preparation", "Critical", 90),
        ("Revise core Python, SQL, FastAPI or React interview weak spots", "Revision", "High", 75),
        ("Polish resume, LinkedIn outreach or GitHub portfolio", "Projects", "High", 60),
        ("English mock HR & technical interview practice", "English", "Medium", 30),
    ],
}

# Specific Day 1–7 kickoffs honoring user's exact starting point (2–3 Python OOP classes left!)
FIRST_WEEK_OBJECTIVES = {
    date(2027, 1, 1): (
        "Day 1 Kickoff: Complete remaining Python OOP class (1 of 3) & set 2027 mission",
        [
            ("Complete remaining Python OOP class #1 (hands-on coding + notes)", "OOP", "Critical", 90, True),
            ("Revise constructors, instance/class variables & methods", "OOP", "High", 60, True),
            ("Solve 3 OOP modeling exercises in Python", "Python", "High", 60, True),
            ("Write 2027 commitment & January study schedule in notes", "Revision", "Medium", 30, False),
            ("English self-introduction & career goal speaking practice (10 min)", "English", "Medium", 20, True),
        ],
    ),
    date(2027, 1, 2): (
        "Complete remaining Python OOP class (2 of 3) & Encapsulation revision",
        [
            ("Complete remaining Python OOP class #2 (hands-on coding + notes)", "OOP", "Critical", 90, True),
            ("Revise encapsulation, private attributes & @property decorators", "OOP", "High", 60, True),
            ("Build a BankAccount class with strict validation & unit checks", "Python", "High", 60, True),
            ("English explanation: Explain encapsulation in your own words", "English", "Medium", 20, True),
        ],
    ),
    date(2027, 1, 3): (
        "Complete final remaining Python OOP class (3 of 3) & Inheritance revision",
        [
            ("Complete remaining Python OOP class #3 (finish OOP classes!)", "OOP", "Critical", 90, True),
            ("Revise inheritance, super(), method overriding & MRO", "OOP", "High", 60, True),
            ("Build an Employee/Developer/Manager inheritance hierarchy", "Python", "High", 60, True),
            ("Optional: Review UML diagramming basics for class relationships", "OOP", "Low", 30, False),
            ("English explanation: Inheritance vs Composition", "English", "Medium", 20, True),
        ],
    ),
    date(2027, 1, 4): (
        "Polymorphism, Duck Typing & Abstraction Deep Revision",
        [
            ("Revise polymorphism & duck typing with real Python examples", "OOP", "Critical", 75, True),
            ("Revise abstraction using abc.ABC and @abstractmethod", "OOP", "High", 75, True),
            ("Implement PaymentProcessor abstract interface demo", "Python", "High", 60, True),
            ("English technical summary: 4 pillars of OOP", "English", "Medium", 25, True),
        ],
    ),
    date(2027, 1, 5): (
        "Functions, Decorators, *args/**kwargs & Closures Revision",
        [
            ("Revise *args, **kwargs, lambda, map/filter & first-class functions", "Python", "Critical", 75, True),
            ("Build 2 practical decorators (timer & logger)", "Python", "High", 75, True),
            ("Revise closures & scope (LEGB rule)", "Revision", "High", 45, True),
            ("Optional: Read Python typing hints introduction", "Python", "Low", 30, False),
        ],
    ),
    date(2027, 1, 6): (
        "Modules, Packages & Virtual Environments Revision",
        [
            ("Structure a multi-file Python package with __init__.py", "Python", "Critical", 75, True),
            ("Revise venv, pip, requirements.txt & imports hygiene", "Python", "High", 60, True),
            ("Refactor Week 1 OOP exercises into clean modular package", "OOP", "High", 60, True),
            ("English speaking: Explain how Python imports work", "English", "Medium", 20, True),
        ],
    ),
    date(2027, 1, 7): (
        "Week 1 Checkpoint: Full OOP Mastery & Reflection",
        [
            ("Solve 5 mixed OOP + functions revision challenges", "Revision", "Critical", 90, True),
            ("Review weak spots from Week 1 & update notes", "OOP", "High", 60, True),
            ("Complete Week 1 Weekly Reflection & score", "Revision", "High", 30, True),
            ("Optional: Preview Week 2 exception & file handling topics", "Python", "Low", 30, False),
        ],
    ),
}


def seed_settings(db: Session) -> None:
    existing_keys = {
        row[0] for row in db.execute(select(AppSettings.key)).all()
    }
    for key, (val, val_type, desc, cat) in DEFAULT_SETTINGS.items():
        if key not in existing_keys:
            db.add(
                AppSettings(
                    key=key,
                    value=val,
                    value_type=val_type,
                    description=desc,
                    category=cat,
                )
            )
    db.commit()


def seed_roadmap_and_year(db: Session, year: int = 2027) -> dict:
    """Idempotently seed settings, 12 phases, 52 weeks, topics, 365 daily plans & attendance."""
    seed_settings(db)

    existing_phases = db.execute(
        select(func.count(RoadmapPhase.id)).where(RoadmapPhase.year == year)
    ).scalar_one()

    if existing_phases == 0:
        phase_by_month: Dict[int, RoadmapPhase] = {}
        for idx, pdata in enumerate(PHASES_DATA, start=1):
            phase = RoadmapPhase(
                year=year,
                month_number=pdata["month"],
                title=pdata["title"],
                subtitle=pdata["subtitle"],
                description=pdata["description"],
                status="Not Started",
                target_hours=pdata["target_hours"],
                order_index=idx,
                accent_color=pdata["accent_color"],
            )
            db.add(phase)
            db.flush()
            phase_by_month[pdata["month"]] = phase

            # Create MonthlyReview shell
            db.add(
                MonthlyReview(
                    year=year,
                    month_number=pdata["month"],
                    phase_id=phase.id,
                    main_objectives=pdata["subtitle"],
                )
            )

        # Create 52 weeks covering Jan 1 - Dec 31, 2027 cleanly
        week_by_num: Dict[int, RoadmapWeek] = {}
        month_week_counters: Dict[int, int] = {m: 0 for m in range(1, 13)}
        for wk in range(1, 53):
            w_start, w_end = week_date_range(wk, year)
            # Assign week to the month containing its midpoint
            midpoint = w_start + timedelta(days=(w_end - w_start).days // 2)
            month_num = midpoint.month
            phase = phase_by_month[month_num]

            w_idx = month_week_counters[month_num]
            month_week_counters[month_num] += 1
            templates = WEEK_TEMPLATES_BY_MONTH[month_num]
            t_title, t_obj = templates[min(w_idx, len(templates) - 1)]

            week = RoadmapWeek(
                phase_id=phase.id,
                year=year,
                week_number=wk,
                start_date=w_start,
                end_date=w_end,
                title=t_title,
                objective=t_obj,
                status="Not Started",
                order_index=wk,
            )
            db.add(week)
            db.flush()
            week_by_num[wk] = week

            db.add(
                WeeklyReview(
                    year=year,
                    week_number=wk,
                    week_id=week.id,
                    start_date=w_start,
                    end_date=w_end,
                    main_objective=t_obj,
                    targets_json="[]",
                )
            )

        # Seed topics for each phase and attach them evenly across that phase's weeks
        weeks_by_phase: Dict[int, List[RoadmapWeek]] = {}
        for wk in week_by_num.values():
            weeks_by_phase.setdefault(wk.phase_id, []).append(wk)

        for pdata in PHASES_DATA:
            phase = phase_by_month[pdata["month"]]
            p_weeks = sorted(weeks_by_phase.get(phase.id, []), key=lambda w: w.week_number)
            topics = pdata["topics"]
            for t_idx, (title, cat, is_ms, est_hrs) in enumerate(topics, start=1):
                assigned_week_id = None
                if p_weeks:
                    w_pos = min(
                        int(((t_idx - 1) / max(len(topics), 1)) * len(p_weeks)),
                        len(p_weeks) - 1,
                    )
                    assigned_week_id = p_weeks[w_pos].id
                db.add(
                    RoadmapTopic(
                        phase_id=phase.id,
                        week_id=assigned_week_id,
                        title=title,
                        category=cat,
                        is_completed=False,
                        completed_at=None,
                        is_milestone=is_ms,
                        estimated_hours=est_hrs,
                        order_index=t_idx,
                    )
                )

        db.commit()
    else:
        phase_by_month = {
            p.month_number: p
            for p in db.execute(select(RoadmapPhase).where(RoadmapPhase.year == year)).scalars().all()
        }
        week_by_num = {
            w.week_number: w
            for w in db.execute(select(RoadmapWeek).where(RoadmapWeek.year == year)).scalars().all()
        }

    # Ensure all 365 daily plans exist (Jan 1 - Dec 31, 2027)
    existing_dates = {
        row[0]
        for row in db.execute(
            select(DailyPlan.plan_date).where(
                DailyPlan.plan_date.between(date(year, 1, 1), date(year, 12, 31))
            )
        ).all()
    }

    # Pre-fetch topics per phase so generated daily plans reference real roadmap topics!
    topics_by_month: Dict[int, List[str]] = {}
    for pdata in PHASES_DATA:
        topics_by_month[pdata["month"]] = [t[0] for t in pdata["topics"]]

    created_plans = 0
    current = date(year, 1, 1)
    year_end = date(year, 12, 31)
    while current <= year_end:
        if current not in existing_dates:
            day_num = day_of_year_2027(current)
            m_num = current.month
            wk_num = week_number_for_date(current, year)
            phase = phase_by_month.get(m_num)
            week = week_by_num.get(wk_num)
            month_topics = topics_by_month.get(m_num, [])

            if current in FIRST_WEEK_OBJECTIVES:
                objective, task_specs = FIRST_WEEK_OBJECTIVES[current]
            else:
                dom = current.day
                topic_focus = month_topics[(dom - 1) % len(month_topics)] if month_topics else f"Month {m_num} core practice"
                is_sunday = current.weekday() == 6
                if is_sunday:
                    objective = f"Weekly Review & Revision — Week {wk_num}: {topic_focus}"
                    task_specs = [
                        (f"Revise key concepts from Week {wk_num}: {topic_focus}", "Revision", "Critical", 90, True),
                        ("Solve practice / debugging drills for weak areas", "Revision", "High", 60, True),
                        (f"Complete Week {wk_num} reflection & plan next week", "Revision", "High", 30, True),
                        ("Optional: Explore docs or read engineering article", "English", "Low", 30, False),
                    ]
                else:
                    objective = f"{topic_focus}"
                    curriculum = MONTH_DAILY_CURRICULUM[m_num]
                    task_specs = [
                        (f"{curriculum[0][0]} — ({topic_focus})", curriculum[0][1], curriculum[0][2], curriculum[0][3], True),
                        (curriculum[1][0], curriculum[1][1], curriculum[1][2], curriculum[1][3], True),
                        (curriculum[2][0], curriculum[2][1], curriculum[2][2], curriculum[2][3], True),
                        (curriculum[3][0], curriculum[3][1], curriculum[3][2], curriculum[3][3], False),
                    ]

            plan = DailyPlan(
                plan_date=current,
                day_number=day_num,
                phase_id=phase.id if phase else None,
                week_id=week.id if week else None,
                main_objective=objective[:255],
                target_hours=6.0,
            )
            db.add(plan)
            db.flush()

            for idx, (t_title, cat, prio, est_min, is_req) in enumerate(task_specs, start=1):
                db.add(
                    DailyTask(
                        daily_plan_id=plan.id,
                        title=t_title[:220],
                        category=cat,
                        priority=prio,
                        is_required=is_req,
                        is_completed=False,
                        completed_at=None,
                        estimated_minutes=est_min,
                        actual_minutes=0,
                        order_index=idx,
                    )
                )
            created_plans += 1

        current += timedelta(days=1)

    if created_plans > 0:
        db.commit()

    # Sync all 365 attendance records faithfully
    sync_attendance_for_year(db, year=year, reference_today=today_ist())

    return {
        "phases": db.execute(select(func.count(RoadmapPhase.id))).scalar_one(),
        "weeks": db.execute(select(func.count(RoadmapWeek.id))).scalar_one(),
        "topics": db.execute(select(func.count(RoadmapTopic.id))).scalar_one(),
        "daily_plans": db.execute(select(func.count(DailyPlan.id))).scalar_one(),
        "created_plans": created_plans,
    }
