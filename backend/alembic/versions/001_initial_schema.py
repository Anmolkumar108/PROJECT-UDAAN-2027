"""Initial UDAAN 2027 schema (11 core tables).

Revision ID: 001_initial_schema
Revises:
Create Date: 2027-01-01 00:00:00
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "001_initial_schema"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "roadmap_phases",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("year", sa.Integer(), nullable=False, server_default="2027"),
        sa.Column("month_number", sa.Integer(), nullable=False),
        sa.Column("title", sa.String(150), nullable=False),
        sa.Column("subtitle", sa.String(255), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("status", sa.String(30), nullable=False, server_default="Not Started"),
        sa.Column("target_hours", sa.Float(), nullable=False, server_default="150.0"),
        sa.Column("order_index", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("accent_color", sa.String(20), nullable=False, server_default="#10b981"),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("year", "month_number", name="uq_roadmap_phase_year_month"),
    )
    op.create_index("ix_roadmap_phases_id", "roadmap_phases", ["id"])
    op.create_index("ix_roadmap_phases_month_number", "roadmap_phases", ["month_number"])

    op.create_table(
        "roadmap_weeks",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("phase_id", sa.Integer(), sa.ForeignKey("roadmap_phases.id", ondelete="CASCADE"), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False, server_default="2027"),
        sa.Column("week_number", sa.Integer(), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("title", sa.String(180), nullable=False),
        sa.Column("objective", sa.Text(), nullable=True),
        sa.Column("status", sa.String(30), nullable=False, server_default="Not Started"),
        sa.Column("order_index", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("year", "week_number", name="uq_roadmap_week_year_num"),
    )
    op.create_index("ix_roadmap_weeks_id", "roadmap_weeks", ["id"])
    op.create_index("ix_roadmap_weeks_phase_id", "roadmap_weeks", ["phase_id"])
    op.create_index("ix_roadmap_weeks_week_number", "roadmap_weeks", ["week_number"])
    op.create_index("ix_roadmap_weeks_dates", "roadmap_weeks", ["start_date", "end_date"])

    op.create_table(
        "roadmap_topics",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("phase_id", sa.Integer(), sa.ForeignKey("roadmap_phases.id", ondelete="CASCADE"), nullable=False),
        sa.Column("week_id", sa.Integer(), sa.ForeignKey("roadmap_weeks.id", ondelete="SET NULL"), nullable=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("category", sa.String(50), nullable=False, server_default="Python"),
        sa.Column("is_completed", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.Column("is_milestone", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("estimated_hours", sa.Float(), nullable=False, server_default="2.0"),
        sa.Column("order_index", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_roadmap_topics_id", "roadmap_topics", ["id"])
    op.create_index("ix_roadmap_topics_phase_id", "roadmap_topics", ["phase_id"])
    op.create_index("ix_roadmap_topics_week_id", "roadmap_topics", ["week_id"])
    op.create_index("ix_roadmap_topics_category", "roadmap_topics", ["category"])

    op.create_table(
        "daily_plans",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("plan_date", sa.Date(), nullable=False),
        sa.Column("day_number", sa.Integer(), nullable=False),
        sa.Column("phase_id", sa.Integer(), sa.ForeignKey("roadmap_phases.id", ondelete="SET NULL"), nullable=True),
        sa.Column("week_id", sa.Integer(), sa.ForeignKey("roadmap_weeks.id", ondelete="SET NULL"), nullable=True),
        sa.Column("main_objective", sa.String(255), nullable=False, server_default=""),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("reflection", sa.Text(), nullable=True),
        sa.Column("mood", sa.String(40), nullable=True),
        sa.Column("target_hours", sa.Float(), nullable=False, server_default="6.0"),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("plan_date", name="uq_daily_plans_plan_date"),
    )
    op.create_index("ix_daily_plans_id", "daily_plans", ["id"])
    op.create_index("ix_daily_plans_plan_date", "daily_plans", ["plan_date"])
    op.create_index("ix_daily_plans_day_number", "daily_plans", ["day_number"])
    op.create_index("ix_daily_plans_phase_id", "daily_plans", ["phase_id"])
    op.create_index("ix_daily_plans_week_id", "daily_plans", ["week_id"])

    op.create_table(
        "daily_tasks",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("daily_plan_id", sa.Integer(), sa.ForeignKey("daily_plans.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(220), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("category", sa.String(50), nullable=False, server_default="Python"),
        sa.Column("priority", sa.String(20), nullable=False, server_default="Medium"),
        sa.Column("is_required", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        sa.Column("is_completed", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("completed_at", sa.DateTime(), nullable=True),
        sa.Column("estimated_minutes", sa.Integer(), nullable=False, server_default="60"),
        sa.Column("actual_minutes", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("order_index", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_daily_tasks_id", "daily_tasks", ["id"])
    op.create_index("ix_daily_tasks_daily_plan_id", "daily_tasks", ["daily_plan_id"])
    op.create_index("ix_daily_tasks_category", "daily_tasks", ["category"])
    op.create_index("ix_daily_tasks_is_completed", "daily_tasks", ["is_completed"])
    op.create_index("ix_daily_tasks_plan_required", "daily_tasks", ["daily_plan_id", "is_required"])

    op.create_table(
        "attendance_records",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("record_date", sa.Date(), nullable=False),
        sa.Column("daily_plan_id", sa.Integer(), sa.ForeignKey("daily_plans.id", ondelete="SET NULL"), nullable=True),
        sa.Column("status", sa.String(20), nullable=False, server_default="UPCOMING"),
        sa.Column("required_total", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("required_completed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("optional_total", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("optional_completed", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("completion_percentage", sa.Float(), nullable=False, server_default="0.0"),
        sa.Column("study_minutes", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("first_completed_at", sa.DateTime(), nullable=True),
        sa.Column("last_completed_at", sa.DateTime(), nullable=True),
        sa.Column("last_calculated_at", sa.DateTime(), nullable=False),
        sa.Column("is_locked", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("record_date", name="uq_attendance_records_date"),
    )
    op.create_index("ix_attendance_records_id", "attendance_records", ["id"])
    op.create_index("ix_attendance_records_record_date", "attendance_records", ["record_date"])
    op.create_index("ix_attendance_records_daily_plan_id", "attendance_records", ["daily_plan_id"])
    op.create_index("ix_attendance_records_status", "attendance_records", ["status"])

    op.create_table(
        "study_sessions",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("session_date", sa.Date(), nullable=False),
        sa.Column("daily_plan_id", sa.Integer(), sa.ForeignKey("daily_plans.id", ondelete="SET NULL"), nullable=True),
        sa.Column("category", sa.String(50), nullable=False),
        sa.Column("title", sa.String(200), nullable=True),
        sa.Column("started_at", sa.DateTime(), nullable=False),
        sa.Column("ended_at", sa.DateTime(), nullable=False),
        sa.Column("duration_minutes", sa.Integer(), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_study_sessions_id", "study_sessions", ["id"])
    op.create_index("ix_study_sessions_session_date", "study_sessions", ["session_date"])
    op.create_index("ix_study_sessions_daily_plan_id", "study_sessions", ["daily_plan_id"])
    op.create_index("ix_study_sessions_category", "study_sessions", ["category"])
    op.create_index("ix_study_sessions_date_category", "study_sessions", ["session_date", "category"])

    op.create_table(
        "projects",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("name", sa.String(180), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("tech_stack", sa.String(300), nullable=False, server_default=""),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("target_date", sa.Date(), nullable=True),
        sa.Column("completed_date", sa.Date(), nullable=True),
        sa.Column("status", sa.String(30), nullable=False, server_default="Planned"),
        sa.Column("github_url", sa.String(500), nullable=True),
        sa.Column("live_url", sa.String(500), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("is_featured", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_projects_id", "projects", ["id"])
    op.create_index("ix_projects_name", "projects", ["name"])
    op.create_index("ix_projects_status", "projects", ["status"])

    op.create_table(
        "weekly_reviews",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("year", sa.Integer(), nullable=False, server_default="2027"),
        sa.Column("week_number", sa.Integer(), nullable=False),
        sa.Column("week_id", sa.Integer(), sa.ForeignKey("roadmap_weeks.id", ondelete="SET NULL"), nullable=True),
        sa.Column("start_date", sa.Date(), nullable=False),
        sa.Column("end_date", sa.Date(), nullable=False),
        sa.Column("main_objective", sa.String(255), nullable=False, server_default=""),
        sa.Column("targets_json", sa.Text(), nullable=False, server_default="[]"),
        sa.Column("wins", sa.Text(), nullable=True),
        sa.Column("challenges", sa.Text(), nullable=True),
        sa.Column("reflection", sa.Text(), nullable=True),
        sa.Column("rating", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("year", "week_number", name="uq_weekly_review_year_week"),
    )
    op.create_index("ix_weekly_reviews_id", "weekly_reviews", ["id"])
    op.create_index("ix_weekly_reviews_week_number", "weekly_reviews", ["week_number"])
    op.create_index("ix_weekly_reviews_week_id", "weekly_reviews", ["week_id"])

    op.create_table(
        "monthly_reviews",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("year", sa.Integer(), nullable=False, server_default="2027"),
        sa.Column("month_number", sa.Integer(), nullable=False),
        sa.Column("phase_id", sa.Integer(), sa.ForeignKey("roadmap_phases.id", ondelete="SET NULL"), nullable=True),
        sa.Column("main_objectives", sa.Text(), nullable=True),
        sa.Column("wins", sa.Text(), nullable=True),
        sa.Column("challenges", sa.Text(), nullable=True),
        sa.Column("reflection", sa.Text(), nullable=True),
        sa.Column("rating", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
        sa.UniqueConstraint("year", "month_number", name="uq_monthly_review_year_month"),
    )
    op.create_index("ix_monthly_reviews_id", "monthly_reviews", ["id"])
    op.create_index("ix_monthly_reviews_month_number", "monthly_reviews", ["month_number"])
    op.create_index("ix_monthly_reviews_phase_id", "monthly_reviews", ["phase_id"])

    op.create_table(
        "app_settings",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("key", sa.String(100), nullable=False, unique=True),
        sa.Column("value", sa.Text(), nullable=False, server_default=""),
        sa.Column("value_type", sa.String(20), nullable=False, server_default="string"),
        sa.Column("description", sa.String(255), nullable=True),
        sa.Column("category", sa.String(50), nullable=False, server_default="general"),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_app_settings_id", "app_settings", ["id"])
    op.create_index("ix_app_settings_key", "app_settings", ["key"])


def downgrade() -> None:
    op.drop_table("app_settings")
    op.drop_table("monthly_reviews")
    op.drop_table("weekly_reviews")
    op.drop_table("projects")
    op.drop_table("study_sessions")
    op.drop_table("attendance_records")
    op.drop_table("daily_tasks")
    op.drop_table("daily_plans")
    op.drop_table("roadmap_topics")
    op.drop_table("roadmap_weeks")
    op.drop_table("roadmap_phases")
