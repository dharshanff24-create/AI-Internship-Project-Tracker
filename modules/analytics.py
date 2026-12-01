"""Analytics, timeline aggregation, deadline monitoring, and ranking functions."""

from __future__ import annotations

from datetime import date, timedelta
from typing import Optional, Tuple

import numpy as np
import pandas as pd

from modules.data_manager import (
    TASK_DIFFICULTIES,
    TASK_STATUSES,
    parse_iso_date,
)


def apply_date_filter(
    tasks_df: pd.DataFrame,
    submissions_df: pd.DataFrame,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Filter tasks (by assigned_date) and submissions (by submitted_date) within range."""
    f_tasks = tasks_df.copy()
    f_subs = submissions_df.copy()

    if not f_tasks.empty and (start_date or end_date):
        assigned_dates = f_tasks["assigned_date"].apply(parse_iso_date)
        mask = pd.Series(True, index=f_tasks.index)
        if start_date:
            mask &= assigned_dates.apply(lambda d: d >= start_date if d else True)
        if end_date:
            mask &= assigned_dates.apply(lambda d: d <= end_date if d else True)
        f_tasks = f_tasks[mask].reset_index(drop=True)

    if not f_subs.empty and (start_date or end_date):
        sub_dates = f_subs["submitted_date"].apply(parse_iso_date)
        mask = pd.Series(True, index=f_subs.index)
        if start_date:
            mask &= sub_dates.apply(lambda d: d >= start_date if d else True)
        if end_date:
            mask &= sub_dates.apply(lambda d: d <= end_date if d else True)
        f_subs = f_subs[mask].reset_index(drop=True)

    return f_tasks, f_subs


def get_task_status_distribution(tasks_df: pd.DataFrame) -> pd.DataFrame:
    """Return ordered counts and percentages for every task status."""
    counts = tasks_df["status"].value_counts().to_dict() if not tasks_df.empty else {}
    total = sum(counts.values())
    rows = []
    for status in TASK_STATUSES:
        cnt = int(counts.get(status, 0))
        pct = round((cnt / total) * 100.0, 1) if total > 0 else 0.0
        rows.append({"status": status, "count": cnt, "percentage": pct})
    return pd.DataFrame(rows)


def get_difficulty_comparison(tasks_df: pd.DataFrame) -> pd.DataFrame:
    """Compare total, completed, in-progress, and pending tasks by difficulty."""
    rows = []
    for diff in TASK_DIFFICULTIES:
        sub = tasks_df[tasks_df["difficulty"] == diff] if not tasks_df.empty else pd.DataFrame()
        total = int(len(sub))
        completed = int((sub["status"] == "Completed").sum()) if total else 0
        in_progress = int((sub["status"] == "In Progress").sum()) if total else 0
        under_review = int((sub["status"] == "Under Review").sum()) if total else 0
        not_started = int((sub["status"] == "Not Started").sum()) if total else 0
        rate = round((completed / total) * 100.0, 1) if total > 0 else 0.0
        rows.append(
            {
                "difficulty": diff,
                "total": total,
                "completed": completed,
                "in_progress": in_progress,
                "under_review": under_review,
                "not_started": not_started,
                "completion_rate": rate,
            }
        )
    return pd.DataFrame(rows)


def get_weekly_progress(
    tasks_df: pd.DataFrame,
    submissions_df: pd.DataFrame,
) -> pd.DataFrame:
    """Aggregate weekly completed tasks, submissions, and cumulative progress."""
    cols = [
        "week_start",
        "week_label",
        "tasks_completed",
        "submissions_count",
        "avg_score",
        "cumulative_completed",
        "cumulative_completion_pct",
    ]
    total_tasks = int(len(tasks_df)) if not tasks_df.empty else 0

    comp_dates = []
    if not tasks_df.empty:
        comp_df = tasks_df[tasks_df["status"] == "Completed"]
        for d_str in comp_df["completed_date"]:
            d = parse_iso_date(d_str)
            if d:
                week_start = d - timedelta(days=d.weekday())
                comp_dates.append(week_start)

    sub_records = []
    if not submissions_df.empty:
        for _, r in submissions_df.iterrows():
            d = parse_iso_date(r["submitted_date"])
            if d:
                week_start = d - timedelta(days=d.weekday())
                score_val = pd.to_numeric(r["score"], errors="coerce")
                sub_records.append(
                    {
                        "week_start": week_start,
                        "score": None if pd.isna(score_val) else float(score_val),
                    }
                )

    all_weeks = sorted(set(comp_dates) | {r["week_start"] for r in sub_records})
    if not all_weeks:
        return pd.DataFrame(columns=cols)

    comp_series = pd.Series(comp_dates).value_counts().to_dict() if comp_dates else {}
    sub_df = pd.DataFrame(sub_records)

    rows = []
    running_comp = 0
    for wk in all_weeks:
        wk_comp = int(comp_series.get(wk, 0))
        running_comp += wk_comp
        if not sub_df.empty:
            wk_subs = sub_df[sub_df["week_start"] == wk]
            sub_cnt = int(len(wk_subs))
            valid_scores = wk_subs["score"].dropna()
            avg_sc = round(float(valid_scores.mean()), 1) if len(valid_scores) > 0 else np.nan
        else:
            sub_cnt = 0
            avg_sc = np.nan

        cum_pct = round((running_comp / total_tasks) * 100.0, 1) if total_tasks > 0 else 0.0
        rows.append(
            {
                "week_start": wk.isoformat(),
                "week_label": wk.strftime("%b %d"),
                "tasks_completed": wk_comp,
                "submissions_count": sub_cnt,
                "avg_score": avg_sc,
                "cumulative_completed": running_comp,
                "cumulative_completion_pct": cum_pct,
            }
        )

    return pd.DataFrame(rows, columns=cols)


def get_student_ranking(student_progress_df: pd.DataFrame) -> pd.DataFrame:
    """Rank students using a transparent weighted composite of completion & score."""
    if student_progress_df.empty:
        return pd.DataFrame()

    ranked = student_progress_df.copy()
    ranked["performance_index"] = (
        0.55 * ranked["completion_rate"] + 0.45 * ranked["avg_score"]
    ).round(1)
    ranked = ranked.sort_values(
        by=["performance_index", "completion_rate", "avg_score"],
        ascending=[False, False, False],
    ).reset_index(drop=True)
    ranked.insert(0, "rank", np.arange(1, len(ranked) + 1))
    return ranked


def get_recent_activities(
    tasks_df: pd.DataFrame,
    submissions_df: pd.DataFrame,
    milestones_df: pd.DataFrame,
    students_df: pd.DataFrame,
    limit: int = 15,
) -> pd.DataFrame:
    """Build a unified chronological feed of recent completions, reviews, and milestones."""
    name_map = (
        dict(zip(students_df["student_id"], students_df["student_name"]))
        if not students_df.empty
        else {}
    )
    events = []

    if not submissions_df.empty:
        for _, r in submissions_df.iterrows():
            dt = parse_iso_date(r["submitted_date"])
            if dt:
                sid = r["student_id"]
                score_txt = f" (Score: {r['score']:.0f}%)" if pd.notna(r["score"]) else ""
                events.append(
                    {
                        "date": dt.isoformat(),
                        "student_id": sid,
                        "student_name": name_map.get(sid, sid),
                        "category": "Submission",
                        "activity": f"{r['activity_note'] or r['task_id']}{score_txt}",
                        "status": r["review_status"],
                    }
                )

    if not milestones_df.empty:
        for _, m in milestones_df.iterrows():
            if m["status"] == "Achieved":
                dt = parse_iso_date(m["achieved_date"])
                if dt:
                    sid = m["student_id"]
                    events.append(
                        {
                            "date": dt.isoformat(),
                            "student_id": sid,
                            "student_name": name_map.get(sid, sid),
                            "category": "Milestone",
                            "activity": f"Achieved milestone: {m['milestone_name']}",
                            "status": "Achieved",
                        }
                    )

    if not tasks_df.empty:
        for _, t in tasks_df.iterrows():
            if t["status"] in {"In Progress", "Not Started"}:
                dt = parse_iso_date(t["assigned_date"])
                if dt:
                    sid = t["student_id"]
                    events.append(
                        {
                            "date": dt.isoformat(),
                            "student_id": sid,
                            "student_name": name_map.get(sid, sid),
                            "category": "Task",
                            "activity": f"Assigned: {t['title']} [{t['difficulty']}]",
                            "status": t["status"],
                        }
                    )

    if not events:
        return pd.DataFrame(
            columns=["date", "student_id", "student_name", "category", "activity", "status"]
        )

    feed_df = pd.DataFrame(events).sort_values(by="date", ascending=False)
    return feed_df.head(limit).reset_index(drop=True)


def get_deadline_monitor(
    tasks_df: pd.DataFrame,
    students_df: pd.DataFrame,
    reference_date: Optional[date] = None,
) -> pd.DataFrame:
    """Classify all tasks by deadline urgency relative to reference_date."""
    ref_date = reference_date or date.today()
    cols = [
        "task_id",
        "title",
        "student_id",
        "student_name",
        "difficulty",
        "status",
        "deadline",
        "days_remaining",
        "urgency",
    ]
    if tasks_df.empty:
        return pd.DataFrame(columns=cols)

    name_map = (
        dict(zip(students_df["student_id"], students_df["student_name"]))
        if not students_df.empty
        else {}
    )
    rows = []
    for _, t in tasks_df.iterrows():
        d_line = parse_iso_date(t["deadline"])
        days_rem = (d_line - ref_date).days if d_line else 999
        if t["status"] == "Completed":
            urgency = "Completed"
        elif days_rem < 0:
            urgency = "Overdue"
        elif days_rem <= 7:
            urgency = "Due Soon"
        else:
            urgency = "Upcoming"

        rows.append(
            {
                "task_id": t["task_id"],
                "title": t["title"],
                "student_id": t["student_id"],
                "student_name": name_map.get(t["student_id"], t["student_id"]),
                "difficulty": t["difficulty"],
                "status": t["status"],
                "deadline": t["deadline"],
                "days_remaining": days_rem,
                "urgency": urgency,
            }
        )

    out = pd.DataFrame(rows, columns=cols)
    priority = {"Overdue": 0, "Due Soon": 1, "Upcoming": 2, "Completed": 3}
    out["_prio"] = out["urgency"].map(priority)
    out = out.sort_values(by=["_prio", "days_remaining"]).drop(columns=["_prio"])
    return out.reset_index(drop=True)


def get_monthly_analytics(
    tasks_df: pd.DataFrame,
    submissions_df: pd.DataFrame,
) -> pd.DataFrame:
    """Aggregate monthly assigned tasks, completions, submissions, and mean scores."""
    cols = [
        "month",
        "tasks_assigned",
        "tasks_completed",
        "submissions_logged",
        "avg_score",
    ]
    months = set()
    assigned_months = []
    completed_months = []
    sub_months = []

    if not tasks_df.empty:
        for _, t in tasks_df.iterrows():
            ad = parse_iso_date(t["assigned_date"])
            if ad:
                ym = ad.strftime("%Y-%m")
                months.add(ym)
                assigned_months.append(ym)
            if t["status"] == "Completed":
                cd = parse_iso_date(t["completed_date"])
                if cd:
                    ym = cd.strftime("%Y-%m")
                    months.add(ym)
                    completed_months.append(ym)

    if not submissions_df.empty:
        for _, s in submissions_df.iterrows():
            sd = parse_iso_date(s["submitted_date"])
            if sd:
                ym = sd.strftime("%Y-%m")
                months.add(ym)
                sc = pd.to_numeric(s["score"], errors="coerce")
                sub_months.append((ym, None if pd.isna(sc) else float(sc)))

    if not months:
        return pd.DataFrame(columns=cols)

    a_counts = pd.Series(assigned_months).value_counts().to_dict() if assigned_months else {}
    c_counts = pd.Series(completed_months).value_counts().to_dict() if completed_months else {}
    sub_df = pd.DataFrame(sub_months, columns=["month", "score"]) if sub_months else pd.DataFrame(columns=["month", "score"])

    rows = []
    for ym in sorted(months):
        if not sub_df.empty:
            m_subs = sub_df[sub_df["month"] == ym]
            s_cnt = int(len(m_subs))
            scores = m_subs["score"].dropna()
            avg_sc = round(float(scores.mean()), 1) if len(scores) > 0 else 0.0
        else:
            s_cnt = 0
            avg_sc = 0.0
        rows.append(
            {
                "month": ym,
                "tasks_assigned": int(a_counts.get(ym, 0)),
                "tasks_completed": int(c_counts.get(ym, 0)),
                "submissions_logged": s_cnt,
                "avg_score": avg_sc,
            }
        )
    return pd.DataFrame(rows, columns=cols)


def experimental_pace_projection(
    student_progress_df: pd.DataFrame,
    reference_date: Optional[date] = None,
) -> pd.DataFrame:
    """[Experimental] Deterministic linear pace projection to end_date.

    Computes historical tasks/week since start_date and extrapolates linearly
    over remaining weeks. Not an ML/AI prediction; assumes constant task velocity.
    """
    ref_date = reference_date or date.today()
    cols = [
        "student_id",
        "student_name",
        "current_completion_pct",
        "weekly_pace_tasks",
        "weeks_remaining",
        "projected_completion_pct",
        "pace_outlook",
    ]
    if student_progress_df.empty:
        return pd.DataFrame(columns=cols)

    rows = []
    for _, r in student_progress_df.iterrows():
        s_dt = parse_iso_date(r["start_date"])
        e_dt = parse_iso_date(r["end_date"])
        total = int(r["total_tasks"])
        comp = int(r["completed_tasks"])
        cur_pct = float(r["completion_rate"])

        if not s_dt or not e_dt or total == 0:
            rows.append(
                {
                    "student_id": r["student_id"],
                    "student_name": r["student_name"],
                    "current_completion_pct": cur_pct,
                    "weekly_pace_tasks": 0.0,
                    "weeks_remaining": 0.0,
                    "projected_completion_pct": cur_pct,
                    "pace_outlook": "Insufficient Data",
                }
            )
            continue

        elapsed_weeks = max((ref_date - s_dt).days / 7.0, 1.0)
        rem_weeks = max((e_dt - ref_date).days / 7.0, 0.0)
        pace = comp / elapsed_weeks
        projected_tasks = min(float(total), comp + pace * rem_weeks)
        proj_pct = round((projected_tasks / total) * 100.0, 1)

        if cur_pct >= 100.0 or proj_pct >= 95.0:
            outlook = "On Pace to Finish"
        elif proj_pct >= 75.0:
            outlook = "Moderate Acceleration Needed"
        else:
            outlook = "Behind Required Pace"

        rows.append(
            {
                "student_id": r["student_id"],
                "student_name": r["student_name"],
                "current_completion_pct": cur_pct,
                "weekly_pace_tasks": round(pace, 2),
                "weeks_remaining": round(rem_weeks, 1),
                "projected_completion_pct": proj_pct,
                "pace_outlook": outlook,
            }
        )

    return pd.DataFrame(rows, columns=cols)
