"""Domain constants for UDAAN 2027."""

TASK_CATEGORIES = [
    "Python",
    "OOP",
    "DSA",
    "SQL",
    "FastAPI",
    "Backend",
    "HTML",
    "CSS",
    "JavaScript",
    "React",
    "Projects",
    "English",
    "Interview Preparation",
    "Revision",
]

TASK_PRIORITIES = ["Low", "Medium", "High", "Critical"]

ATTENDANCE_STATUSES = [
    "PRESENT",
    "PARTIAL",
    "ABSENT",
    "PENDING",   # Today, day not finished yet and no required tasks done yet
    "UPCOMING",  # Future date
]

PROJECT_STATUSES = [
    "Planned",
    "In Progress",
    "Completed",
]

ROADMAP_STATUSES = [
    "Not Started",
    "In Progress",
    "Completed",
]

MOOD_OPTIONS = [
    "Focused",
    "Motivated",
    "Steady",
    "Challenged",
    "Tired",
    "Reflective",
]

MOTIVATIONAL_QUOTES = [
    {
        "quote": "Consistency beats intensity when intensity fades.",
        "author": "UDAAN 2027",
    },
    {
        "quote": "One focused day at a time builds an unstoppable engineer.",
        "author": "UDAAN 2027",
    },
    {
        "quote": "Do not wish for easier bugs; build sharper debugging instincts.",
        "author": "Developer Creed",
    },
    {
        "quote": "Ship small, learn deep, refactor often, stay curious.",
        "author": "Craftsmanship Principles",
    },
    {
        "quote": "365 days of deliberate practice changes the trajectory of a career.",
        "author": "UDAAN 2027",
    },
    {
        "quote": "Depth in fundamentals makes every framework feel familiar.",
        "author": "Software Architecture",
    },
    {
        "quote": "Every commit is proof that you showed up for your future self.",
        "author": "UDAAN 2027",
    },
    {
        "quote": "Clarity comes from writing code, testing assumptions, and reviewing honestly.",
        "author": "Engineering Mindset",
    },
    {
        "quote": "Master the boring basics and the complex systems become clear.",
        "author": "Backend Wisdom",
    },
    {
        "quote": "Your streak is built on ordinary days where you refused to quit.",
        "author": "UDAAN 2027",
    },
]

DEFAULT_SETTINGS = {
    "owner_name": ("Developer", "string", "Display name shown in dashboard welcome", "profile"),
    "daily_study_target_hours": ("6.0", "float", "Daily focused study goal in hours (goal only, not attendance rule)", "goals"),
    "mission_statement": ("Become a job-ready Python Full Stack Developer by December 31, 2027.", "string", "Personal mission statement", "profile"),
    "tagline": ("365 Days. One Mission. One Transformation.", "string", "Application tagline", "profile"),
    "timezone": ("Asia/Kolkata", "string", "Local timezone for dates and attendance", "system"),
    "reminder_enabled": ("false", "bool", "Enable browser reminder notifications", "notifications"),
    "reminder_time": ("09:00", "string", "Preferred daily planning reminder time (HH:MM IST)", "notifications"),
    "evening_review_time": ("21:30", "string", "Preferred evening reflection time (HH:MM IST)", "notifications"),
    "week_starts_on": ("Monday", "string", "First day of the week in planners", "preferences"),
    "theme": ("dark", "string", "Default UI theme", "appearance"),
    "auto_backup_hint": ("true", "bool", "Show periodic backup reminder in settings", "system"),
}
