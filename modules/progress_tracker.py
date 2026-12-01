"""Progress tracking and at-risk student detection logic."""

from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional

import numpy as np
import pandas as pd

from modules.data_manager import parse_iso_date


def calculate_completion_rate(completed_tasks: int, total_tasks: int) -> float:
    """Compute Completion Rate = (Completed Tasks / Total Assigned Tasks) * 100."""
    if total_tasks <= 0:
        return 0.0
    return round((float(completed_tasks) / float(total_tasks)) * 100.0, 1)


def compute_student_progress(
    students_df: pd.DataFrame,
    tasks_df: pd.DataFrame,
    submissions_df: pd.DataFrame,
    milestones_df: pd.DataFrame,
    at_risk_threshold: float = 60.0,
    reference_date: Optional[date] = None,
) -> pd.DataFrame:
    """Aggregate per-student task counts, completion rates, scores, and status."""
    ref_date = reference_date or date.today()
    columns = [
        "student_id",
        "student_name",
        "email",
        "track",
        "mentor",
        "start_date",
        "end_date",
        "registered_status",
        "total_tasks",
        "completed_tasks",
        "in_progress_tasks",
        "under_review_tasks",
        "not_started_tasks",
        "pending_tasks",
        "overdue_tasks",
        "completion_rate",
        "avg_score",
        "scored_submissions",
        "milestones_achieved",
        "milestones_total",
        "milestone_rate",
        "current_status",
    ]
    if students_df.empty:
        return pd.DataFrame(columns=columns)

    rows: List[Dict[str, Any]] = []
    for _, stu in students_df.iterrows():
        sid = stu["student_id"]
        s_tasks = tasks_df[tasks_df["student_id"] == sid] if not tasks_df.empty else pd.DataFrame()
        s_subs = submissions_df[submissions_df["student_id"] == sid] if not submissions_df.empty else pd.DataFrame()
        s_miles = milestones_df[milestones_df["student_id"] == sid] if not milestones_df.empty else pd.DataFrame()

        total_tasks = int(len(s_tasks))
        completed_tasks = int((s_tasks["status"] == "Completed").sum()) if total_tasks else 0
        in_progress_tasks = int((s_tasks["status"] == "In Progress").sum()) if total_tasks else 0
        under_review_tasks = int((s_tasks["status"] == "Under Review").sum()) if total_tasks else 0
        not_started_tasks = int((s_tasks["status"] == "Not Started").sum()) if total_tasks else 0
        pending_tasks = total_tasks - completed_tasks

        overdue_tasks = 0
        if total_tasks:
            for _, t in s_tasks.iterrows():
                if t["status"] != "Completed":
                    d_line = parse_iso_date(t["deadline"])
                    if d_line and d_line < ref_date:
                        overdue_tasks += 1

        completion_rate = calculate_completion_rate(completed_tasks, total_tasks)

        scored = pd.to_numeric(s_subs["score"], errors="coerce").dropna() if not s_subs.empty else pd.Series(dtype=float)
        avg_score = round(float(scored.mean()), 1) if len(scored) > 0 else 0.0

        m_total = int(len(s_miles))
        m_achieved = int((s_miles["status"] == "Achieved").sum()) if m_total else 0
        m_rate = calculate_completion_rate(m_achieved, m_total)

        if total_tasks == 0:
            current_status = "No Tasks"
        elif completion_rate >= 100.0:
            current_status = "Completed"
        elif completion_rate < at_risk_threshold:
            current_status = "At Risk"
        elif overdue_tasks > 0 or completion_rate < min(100.0, at_risk_threshold + 15.0):
            current_status = "Needs Attention"
        else:
            current_status = "On Track"

        rows.append(
            {
                "student_id": sid,
                "student_name": stu["student_name"],
                "email": stu["email"],
                "track": stu.get("track", "Applied AI & ML"),
                "mentor": stu.get("mentor", "Assigned Mentor"),
                "start_date": stu["start_date"],
                "end_date": stu["end_date"],
                "registered_status": stu.get("status", "Active"),
                "total_tasks": total_tasks,
                "completed_tasks": completed_tasks,
                "in_progress_tasks": in_progress_tasks,
                "under_review_tasks": under_review_tasks,
                "not_started_tasks": not_started_tasks,
                "pending_tasks": pending_tasks,
                "overdue_tasks": overdue_tasks,
                "completion_rate": completion_rate,
                "avg_score": avg_score,
                "scored_submissions": int(len(scored)),
                "milestones_achieved": m_achieved,
                "milestones_total": m_total,
                "milestone_rate": m_rate,
                "current_status": current_status,
            }
        )

    return pd.DataFrame(rows, columns=columns)


def compute_overall_kpis(
    student_progress_df: pd.DataFrame,
    tasks_df: pd.DataFrame,
    submissions_df: pd.DataFrame,
    at_risk_threshold: float = 60.0,
) -> Dict[str, Any]:
    """Compute top-level dashboard metrics dynamically from CSV datasets."""
    total_students = int(len(student_progress_df))
    total_tasks = int(len(tasks_df))
    completed_tasks = int((tasks_df["status"] == "Completed").sum()) if total_tasks else 0
    in_progress_tasks = int((tasks_df["status"] == "In Progress").sum()) if total_tasks else 0
    under_review_tasks = int((tasks_df["status"] == "Under Review").sum()) if total_tasks else 0
    not_started_tasks = int((tasks_df["status"] == "Not Started").sum()) if total_tasks else 0
    pending_tasks = total_tasks - completed_tasks

    overall_completion_rate = calculate_completion_rate(completed_tasks, total_tasks)
    avg_student_completion = (
        round(float(student_progress_df["completion_rate"].mean()), 1)
        if not student_progress_df.empty
        else 0.0
    )

    if not submissions_df.empty:
        scores = pd.to_numeric(submissions_df["score"], errors="coerce").dropna()
        avg_performance_score = round(float(scores.mean()), 1) if len(scores) > 0 else 0.0
    else:
        avg_performance_score = 0.0

    students_at_risk = (
        int((student_progress_df["completion_rate"] < at_risk_threshold).sum())
        if not student_progress_df.empty
        else 0
    )

    return {
        "total_students": total_students,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "in_progress_tasks": in_progress_tasks,
        "under_review_tasks": under_review_tasks,
        "not_started_tasks": not_started_tasks,
        "pending_tasks": pending_tasks,
        "overall_completion_rate": overall_completion_rate,
        "avg_completion_rate": avg_student_completion,
        "avg_performance_score": avg_performance_score,
        "students_at_risk": students_at_risk,
    }


def _build_recommendations(
    row: pd.Series,
    student_tasks: pd.DataFrame,
    threshold: float,
) -> str:
    """Generate actionable, deterministic improvement recommendations for an at-risk student."""
    tips: List[str] = []
    rate = float(row["completion_rate"])
    overdue = int(row["overdue_tasks"])
    not_started = int(row["not_started_tasks"])
    avg_score = float(row["avg_score"])

    if overdue > 0:
        tips.append(
            f"Prioritize {overdue} overdue deliverable(s) with an immediate mentor recovery plan."
        )
    if not_started > 0:
        tips.append(
            f"Schedule kickoff checkpoints for {not_started} unstarted task(s) this week."
        )
    if not student_tasks.empty:
        adv_pending = int(
            (
                (student_tasks["difficulty"] == "Advanced")
                & (student_tasks["status"] != "Completed")
            ).sum()
        )
        if adv_pending > 0:
            tips.append(
                f"Break down {adv_pending} pending Advanced task(s) into smaller sub-milestones with pair review."
            )
    if 0 < avg_score < 78.0:
        tips.append(
            f"Average evaluation score ({avg_score:.1f}%) is below target; assign code/rubric walkthrough."
        )
    if rate < threshold * 0.5:
        tips.append("Increase cadence to twice-weekly 1:1 mentor syncs until above threshold.")

    if not tips:
        tips.append(
            f"Completion rate ({rate:.1f}%) is below the {threshold:.0f}% threshold; set weekly task targets."
        )
    return " ".join(tips)


def identify_at_risk_students(
    student_progress_df: pd.DataFrame,
    tasks_df: pd.DataFrame,
    threshold: float = 60.0,
) -> pd.DataFrame:
    """Return students whose completion rate falls below the configured threshold."""
    cols = [
        "student_id",
        "student_name",
        "email",
        "track",
        "mentor",
        "total_tasks",
        "completed_tasks",
        "pending_tasks",
        "overdue_tasks",
        "completion_rate",
        "avg_score",
        "risk_severity",
        "recommendations",
    ]
    if student_progress_df.empty:
        return pd.DataFrame(columns=cols)

    at_risk = student_progress_df[student_progress_df["completion_rate"] < threshold].copy()
    if at_risk.empty:
        return pd.DataFrame(columns=cols)

    recs: List[str] = []
    severities: List[str] = []
    for _, row in at_risk.iterrows():
        s_tasks = (
            tasks_df[tasks_df["student_id"] == row["student_id"]]
            if not tasks_df.empty
            else pd.DataFrame()
        )
        recs.append(_build_recommendations(row, s_tasks, threshold))
        rate = float(row["completion_rate"])
        if rate < threshold * 0.5 or int(row["overdue_tasks"]) >= 2:
            severities.append("High")
        else:
            severities.append("Moderate")

    at_risk["risk_severity"] = severities
    at_risk["recommendations"] = recs
    at_risk = at_risk.sort_values(
        by=["completion_rate", "overdue_tasks"], ascending=[True, False]
    )
    return at_risk[cols].reset_index(drop=True)
