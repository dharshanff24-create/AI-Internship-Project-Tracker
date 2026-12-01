"""Comprehensive automated tests for AI Internship Progress Tracker."""

from __future__ import annotations

import io
import sys
from datetime import date
from pathlib import Path

import pytest
from openpyxl import load_workbook

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from modules.analytics import (
    apply_date_filter,
    experimental_pace_projection,
    get_deadline_monitor,
    get_difficulty_comparison,
    get_monthly_analytics,
    get_recent_activities,
    get_student_ranking,
    get_task_status_distribution,
    get_weekly_progress,
)
from modules.data_manager import DataManager, ValidationError
from modules.progress_tracker import (
    calculate_completion_rate,
    compute_overall_kpis,
    compute_student_progress,
    identify_at_risk_students,
)
from modules.report_generator import (
    dataframe_to_csv_bytes,
    generate_at_risk_pdf,
    generate_excel_workbook,
    generate_individual_student_pdf,
    generate_monthly_analytics_pdf,
    generate_overall_performance_pdf,
    generate_task_completion_pdf,
)
from modules.visualizations import (
    mpl_completion_donut,
    mpl_difficulty_comparison,
    mpl_student_performance_bar,
    mpl_task_status_pie,
    mpl_weekly_progress_line,
    plotly_completion_donut,
    plotly_difficulty_comparison,
    plotly_student_performance_bar,
    plotly_task_status_pie,
    plotly_weekly_progress_line,
)


def test_csv_auto_creation_and_demo_data(tmp_path: Path) -> None:
    dm = DataManager(data_dir=tmp_path)
    data = dm.load_all()
    assert (tmp_path / "students.csv").exists()
    assert (tmp_path / "tasks.csv").exists()
    assert (tmp_path / "submissions.csv").exists()
    assert (tmp_path / "milestones.csv").exists()
    assert "DAS015035" in set(data["students"]["student_id"])
    assert len(data["students"]) == 10
    assert len(data["tasks"]) >= 40


def test_student_crud_and_validation(tmp_path: Path) -> None:
    dm = DataManager(data_dir=tmp_path)

    # Duplicate ID rejected (case-insensitive)
    with pytest.raises(ValidationError):
        dm.add_student(
            student_id="das015035",
            student_name="Duplicate",
            email="dup@dataalcott.in",
            start_date="2026-09-01",
            end_date="2026-12-31",
        )

    # Invalid email rejected
    with pytest.raises(ValidationError):
        dm.add_student(
            student_id="DAS015099",
            student_name="Bad Email",
            email="not-an-email",
            start_date="2026-09-01",
            end_date="2026-12-31",
        )

    # End date before start date rejected
    with pytest.raises(ValidationError):
        dm.add_student(
            student_id="DAS015099",
            student_name="Bad Dates",
            email="valid@dataalcott.in",
            start_date="2026-10-01",
            end_date="2026-09-01",
        )

    # Valid add + milestone auto-init
    sid = dm.add_student(
        student_id="DAS015099",
        student_name="Test Intern",
        email="test.intern@dataalcott.in",
        start_date="2026-09-01",
        end_date="2026-12-31",
    )
    assert sid == "DAS015099"
    assert len(dm.load_milestones()[dm.load_milestones()["student_id"] == sid]) == 6

    # Update
    dm.update_student(
        student_id=sid,
        student_name="Test Intern Updated",
        email="updated@dataalcott.in",
        start_date="2026-09-01",
        end_date="2026-12-31",
        track="Data Science",
        mentor="Priya Nair",
        status="Active",
    )
    stu_row = dm.load_students()[dm.load_students()["student_id"] == sid].iloc[0]
    assert stu_row["student_name"] == "Test Intern Updated"

    # Delete cascades cleanly
    dm.add_task(
        title="Cascade Task",
        description="Check cascade delete",
        student_id=sid,
        difficulty="Beginner",
        status="Completed",
        assigned_date="2026-09-05",
        deadline="2026-09-15",
        score=88.0,
    )
    dm.delete_student(sid)
    assert sid not in set(dm.load_students()["student_id"])
    assert sid not in set(dm.load_tasks()["student_id"])
    assert sid not in set(dm.load_submissions()["student_id"])
    assert sid not in set(dm.load_milestones()["student_id"])


def test_task_crud_and_progress_calculations(tmp_path: Path) -> None:
    dm = DataManager(data_dir=tmp_path)
    sid = dm.add_student(
        student_id="DAS015088",
        student_name="Progress Tester",
        email="prog@dataalcott.in",
        start_date="2026-09-01",
        end_date="2026-12-31",
    )
    t1 = dm.add_task(
        title="Task 1",
        description="First",
        student_id=sid,
        difficulty="Beginner",
        status="Not Started",
        assigned_date="2026-09-05",
        deadline="2026-09-20",
    )
    t2 = dm.add_task(
        title="Task 2",
        description="Second",
        student_id=sid,
        difficulty="Intermediate",
        status="In Progress",
        assigned_date="2026-09-06",
        deadline="2026-09-25",
    )
    dm.update_task(
        task_id=t1,
        title="Task 1",
        description="First",
        student_id=sid,
        difficulty="Beginner",
        status="Completed",
        assigned_date="2026-09-05",
        deadline="2026-09-20",
        score=90.0,
        remarks="Well done",
    )

    data = dm.load_all()
    prog = compute_student_progress(
        data["students"],
        data["tasks"],
        data["submissions"],
        data["milestones"],
        at_risk_threshold=60.0,
        reference_date=date(2026, 12, 1),
    )
    row = prog[prog["student_id"] == sid].iloc[0]
    assert row["total_tasks"] == 2
    assert row["completed_tasks"] == 1
    assert row["completion_rate"] == 50.0
    assert row["avg_score"] == 90.0
    assert row["current_status"] == "At Risk"

    # First Task Completion milestone auto-achieved
    m1 = data["milestones"][
        (data["milestones"]["student_id"] == sid)
        & (data["milestones"]["milestone_name"] == "First Task Completion")
    ].iloc[0]
    assert m1["status"] == "Achieved"

    dm.delete_task(t2)
    assert t2 not in set(dm.load_tasks()["task_id"])
    assert calculate_completion_rate(0, 0) == 0.0
    assert calculate_completion_rate(3, 4) == 75.0


def test_analytics_at_risk_visuals_and_reports(tmp_path: Path) -> None:
    dm = DataManager(data_dir=tmp_path)
    data = dm.load_all()

    f_tasks, f_subs = apply_date_filter(data["tasks"], data["submissions"])
    prog = compute_student_progress(
        data["students"], f_tasks, f_subs, data["milestones"], at_risk_threshold=60.0
    )
    kpis = compute_overall_kpis(prog, f_tasks, f_subs, at_risk_threshold=60.0)
    assert kpis["total_students"] == 10
    assert kpis["total_tasks"] == len(f_tasks)
    assert kpis["students_at_risk"] >= 1

    at_risk_60 = identify_at_risk_students(prog, f_tasks, threshold=60.0)
    at_risk_85 = identify_at_risk_students(prog, f_tasks, threshold=85.0)
    assert len(at_risk_85) >= len(at_risk_60)
    assert all(at_risk_60["recommendations"].str.len() > 10)

    status_df = get_task_status_distribution(f_tasks)
    diff_df = get_difficulty_comparison(f_tasks)
    weekly_df = get_weekly_progress(f_tasks, f_subs)
    ranking_df = get_student_ranking(prog)
    recent_df = get_recent_activities(f_tasks, f_subs, data["milestones"], data["students"])
    deadline_df = get_deadline_monitor(f_tasks, data["students"], reference_date=date(2026, 12, 1))
    monthly_df = get_monthly_analytics(f_tasks, f_subs)
    proj_df = experimental_pace_projection(prog, reference_date=date(2026, 12, 1))

    assert status_df["count"].sum() == len(f_tasks)
    assert diff_df["total"].sum() == len(f_tasks)
    assert not weekly_df.empty
    assert ranking_df["rank"].iloc[0] == 1
    assert not recent_df.empty
    assert not deadline_df.empty
    assert not monthly_df.empty
    assert len(proj_df) == 10

    # Plotly figures
    assert len(plotly_completion_donut(kpis["overall_completion_rate"], kpis["completed_tasks"], kpis["pending_tasks"]).data) == 1
    assert len(plotly_task_status_pie(status_df).data) == 1
    assert len(plotly_student_performance_bar(ranking_df).data) == 2
    assert len(plotly_weekly_progress_line(weekly_df).data) == 2
    assert len(plotly_difficulty_comparison(diff_df).data) == 4

    # Matplotlib PNG bytes
    for img_bytes in [
        mpl_completion_donut(kpis["overall_completion_rate"], kpis["completed_tasks"], kpis["pending_tasks"]),
        mpl_task_status_pie(status_df),
        mpl_student_performance_bar(ranking_df),
        mpl_weekly_progress_line(weekly_df),
        mpl_difficulty_comparison(diff_df),
    ]:
        assert img_bytes.startswith(b"\x89PNG")

    # All 5 PDF reports
    dharshan_row = prog[prog["student_id"] == "DAS015035"].iloc[0]
    dharshan_tasks = f_tasks[f_tasks["student_id"] == "DAS015035"]
    dharshan_miles = data["milestones"][data["milestones"]["student_id"] == "DAS015035"]

    pdfs = [
        generate_individual_student_pdf(dharshan_row, dharshan_tasks, dharshan_miles),
        generate_overall_performance_pdf(kpis, ranking_df, status_df, diff_df),
        generate_task_completion_pdf(f_tasks, data["students"], status_df, diff_df),
        generate_at_risk_pdf(at_risk_60, 60.0, kpis["total_students"]),
        generate_monthly_analytics_pdf(monthly_df, weekly_df, kpis),
    ]
    for pdf in pdfs:
        assert pdf.startswith(b"%PDF-")
        assert len(pdf) > 2000

    # OpenPyXL Excel workbook
    xlsx = generate_excel_workbook(
        kpis, prog, f_tasks, f_subs, data["milestones"], at_risk_60, monthly_df
    )
    wb = load_workbook(io.BytesIO(xlsx))
    assert set(wb.sheetnames) == {
        "Executive Summary",
        "Student Progress",
        "Tasks",
        "Submissions",
        "Milestones",
        "At-Risk Students",
        "Monthly Analytics",
    }

    # CSV export
    csv_bytes = dataframe_to_csv_bytes(prog)
    assert b"DAS015035" in csv_bytes
