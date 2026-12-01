"""AI Internship Progress Tracker — Main Streamlit Application.

Internship Task ID: AI-SS-009
Company: Data Alcott Systems
Student Name: Dharshan M.
Student Code: DAS015035
"""

from __future__ import annotations

import html
from datetime import date, timedelta
from pathlib import Path
from typing import Any, Dict

import pandas as pd
import streamlit as st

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
from modules.data_manager import (
    DEFAULT_ASSETS_DIR,
    MILESTONE_NAMES,
    MILESTONE_STATUSES,
    STUDENT_TRACKS,
    TASK_DIFFICULTIES,
    TASK_STATUSES,
    DataManager,
    ValidationError,
    parse_iso_date,
)
from modules.progress_tracker import (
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
    save_report_file,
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
    plotly_student_profile_chart,
    plotly_task_status_pie,
    plotly_weekly_progress_line,
)


st.set_page_config(
    page_title="AI Internship Progress Tracker | Data Alcott Systems",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ----------------------------------------------------------------------
# SaaS Dark Navy & White Styling with Subtle Blue Accents
# ----------------------------------------------------------------------
def inject_custom_css() -> None:
    st.markdown(
        """
        <style>
        /* Typography & App Canvas */
        html, body, [class*="css"] {
            font-family: 'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif;
        }
        .stApp {
            background-color: #F8FAFC;
            color: #0F172A;
        }
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2.5rem;
            max-width: 1400px;
        }

        /* Dark Navy Sidebar */
        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #091326 0%, #0F1E3A 100%);
            border-right: 1px solid #1E293B;
        }
        section[data-testid="stSidebar"] * {
            color: #E2E8F0;
        }
        section[data-testid="stSidebar"] hr {
            border-color: rgba(148, 163, 184, 0.22);
        }
        section[data-testid="stSidebar"] .stRadio > label {
            font-size: 0.78rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #93C5FD !important;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] label {
            padding: 0.45rem 0.7rem;
            border-radius: 8px;
            transition: background-color 0.18s ease, border-color 0.18s ease;
            border: 1px solid transparent;
            margin-bottom: 0.18rem;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
            background-color: rgba(37, 99, 235, 0.18);
            border-color: rgba(96, 165, 250, 0.35);
        }
        section[data-testid="stSidebar"] input,
        section[data-testid="stSidebar"] [data-baseweb="input"] input {
            color: #0F172A !important;
            background-color: #FFFFFF !important;
        }

        /* Header Banner */
        .saas-header {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 5px solid #2563EB;
            border-radius: 12px;
            padding: 1.05rem 1.35rem;
            margin-bottom: 1.15rem;
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 0.75rem;
            box-shadow: 0 1px 3px rgba(15, 23, 42, 0.04);
        }
        .saas-header-title {
            font-size: 1.38rem;
            font-weight: 700;
            color: #0F172A;
            margin: 0;
            line-height: 1.25;
        }
        .saas-header-sub {
            font-size: 0.86rem;
            color: #475569;
            margin-top: 0.22rem;
        }
        .saas-meta-pill {
            background: #EFF6FF;
            color: #1E3A8A;
            border: 1px solid #BFDBFE;
            border-radius: 999px;
            padding: 0.32rem 0.8rem;
            font-size: 0.78rem;
            font-weight: 600;
            white-space: nowrap;
        }

        /* KPI Cards */
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 12px;
            padding: 0.95rem 1.05rem;
            box-shadow: 0 1px 2px rgba(15, 23, 42, 0.04);
            transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
            height: 100%;
        }
        .kpi-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 14px rgba(15, 23, 42, 0.07);
            border-color: #93C5FD;
        }
        .kpi-label {
            font-size: 0.76rem;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
            margin-bottom: 0.35rem;
        }
        .kpi-value {
            font-size: 1.65rem;
            font-weight: 700;
            color: #0F172A;
            line-height: 1.15;
        }
        .kpi-foot {
            font-size: 0.76rem;
            color: #475569;
            margin-top: 0.35rem;
        }
        .kpi-accent-blue { border-top: 3px solid #2563EB; }
        .kpi-accent-navy { border-top: 3px solid #0F172A; }
        .kpi-accent-green { border-top: 3px solid #10B981; }
        .kpi-accent-amber { border-top: 3px solid #F59E0B; }
        .kpi-accent-red { border-top: 3px solid #EF4444; }

        /* Section Card Wrapper */
        .section-title {
            font-size: 1.02rem;
            font-weight: 700;
            color: #0F172A;
            margin: 0.35rem 0 0.6rem 0;
        }

        /* Progress Bar Component */
        .prog-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 10px;
            padding: 0.85rem 1rem;
            margin-bottom: 0.65rem;
        }
        .prog-bar-track {
            background: #E2E8F0;
            border-radius: 999px;
            height: 9px;
            width: 100%;
            overflow: hidden;
            margin: 0.45rem 0;
        }
        .prog-bar-fill {
            height: 100%;
            border-radius: 999px;
            transition: width 0.25s ease;
        }

        /* Status Pills */
        .badge {
            display: inline-block;
            padding: 0.16rem 0.55rem;
            border-radius: 999px;
            font-size: 0.74rem;
            font-weight: 600;
        }
        .badge-green { background: #DCFCE7; color: #166534; }
        .badge-blue { background: #DBEAFE; color: #1E40AF; }
        .badge-amber { background: #FEF3C7; color: #92400E; }
        .badge-red { background: #FEE2E2; color: #991B1B; }
        .badge-slate { background: #F1F5F9; color: #334155; }

        /* Buttons */
        .stButton > button, .stDownloadButton > button {
            border-radius: 8px;
            font-weight: 600;
            transition: all 0.15s ease;
        }
        section[data-testid="stSidebar"] .stButton > button {
            background-color: #1E3A8A;
            color: #FFFFFF;
            border: 1px solid #3B82F6;
        }
        section[data-testid="stSidebar"] .stButton > button:hover {
            background-color: #2563EB;
            border-color: #60A5FA;
        }

        /* Responsive adjustments */
        @media (max-width: 768px) {
            .saas-header { padding: 0.85rem 1rem; }
            .kpi-value { font-size: 1.35rem; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_card(
    label: str,
    value: str,
    subtitle: str,
    accent: str = "kpi-accent-blue",
) -> None:
    st.markdown(
        f"""
        <div class="kpi-card {accent}">
            <div class="kpi-label">{html.escape(label)}</div>
            <div class="kpi-value">{html.escape(value)}</div>
            <div class="kpi-foot">{html.escape(subtitle)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def status_badge_html(status: str) -> str:
    mapping = {
        "Completed": "badge-green",
        "Achieved": "badge-green",
        "Approved": "badge-green",
        "On Track": "badge-blue",
        "In Progress": "badge-blue",
        "Upcoming": "badge-blue",
        "Needs Attention": "badge-amber",
        "Under Review": "badge-amber",
        "Due Soon": "badge-amber",
        "At Risk": "badge-red",
        "Overdue": "badge-red",
        "High": "badge-red",
        "Needs Revision": "badge-red",
    }
    cls = mapping.get(status, "badge-slate")
    return f'<span class="badge {cls}">{html.escape(status)}</span>'


def render_page_header(title: str, subtitle: str, right_badge: str = "Task ID: AI-SS-009") -> None:
    st.markdown(
        f"""
        <div class="saas-header">
            <div>
                <div class="saas-header-title">{html.escape(title)}</div>
                <div class="saas-header-sub">{html.escape(subtitle)}</div>
            </div>
            <div class="saas-meta-pill">{html.escape(right_badge)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ----------------------------------------------------------------------
# Page 1: Overview Dashboard
# ----------------------------------------------------------------------
def render_overview_dashboard(
    ctx: Dict[str, Any],
) -> None:
    render_page_header(
        "Internship Analytics Overview",
        "Real-time cohort progress, task execution velocity, and performance indicators from live CSV storage.",
        f"Data Alcott Systems · AI-SS-009 · {ctx['filter_label']}",
    )

    kpis = ctx["kpis"]
    # Row 1: 4 Primary KPI Cards
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Total Students",
            str(kpis["total_students"]),
            "Registered internship cohort",
            "kpi-accent-navy",
        )
    with c2:
        render_kpi_card(
            "Total Tasks",
            str(kpis["total_tasks"]),
            "Filtered assigned deliverables",
            "kpi-accent-blue",
        )
    with c3:
        render_kpi_card(
            "Completed Tasks",
            str(kpis["completed_tasks"]),
            f"{kpis['overall_completion_rate']:.1f}% of total tasks",
            "kpi-accent-green",
        )
    with c4:
        render_kpi_card(
            "Tasks In Progress",
            str(kpis["in_progress_tasks"]),
            f"+ {kpis['under_review_tasks']} under review",
            "kpi-accent-blue",
        )

    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

    # Row 2: 4 Secondary KPI Cards
    c5, c6, c7, c8 = st.columns(4)
    with c5:
        render_kpi_card(
            "Pending Tasks",
            str(kpis["pending_tasks"]),
            f"{kpis['not_started_tasks']} not started yet",
            "kpi-accent-amber",
        )
    with c6:
        render_kpi_card(
            "Avg Completion Rate",
            f"{kpis['avg_completion_rate']:.1f}%",
            "Mean student completion %",
            "kpi-accent-blue",
        )
    with c7:
        render_kpi_card(
            "Avg Performance Score",
            f"{kpis['avg_performance_score']:.1f}%",
            "Mean evaluated submission score",
            "kpi-accent-green",
        )
    with c8:
        render_kpi_card(
            "Students At Risk",
            str(kpis["students_at_risk"]),
            f"Below {ctx['threshold']:.0f}% completion threshold",
            "kpi-accent-red" if kpis["students_at_risk"] > 0 else "kpi-accent-green",
        )

    st.markdown("<div style='height:0.75rem'></div>", unsafe_allow_html=True)

    # Charts Row 1: Overall Progress Donut + Task Completion Distribution Pie
    col_left, col_right = st.columns(2)
    with col_left:
        with st.container(border=True):
            fig_donut = plotly_completion_donut(
                kpis["overall_completion_rate"],
                kpis["completed_tasks"],
                kpis["pending_tasks"],
                title="Overall Internship Progress",
            )
            st.plotly_chart(fig_donut, width="stretch")

    with col_right:
        with st.container(border=True):
            fig_pie = plotly_task_status_pie(
                ctx["status_df"],
                title="Task Completion Distribution",
            )
            st.plotly_chart(fig_pie, width="stretch")

    # Charts Row 2: Student Performance Comparison + Weekly Progress Analysis
    col_perf, col_wk = st.columns(2)
    with col_perf:
        with st.container(border=True):
            fig_bar = plotly_student_performance_bar(
                ctx["ranking_df"],
                title="Student Performance Comparison",
            )
            st.plotly_chart(fig_bar, width="stretch")

    with col_wk:
        with st.container(border=True):
            fig_line = plotly_weekly_progress_line(
                ctx["weekly_df"],
                title="Weekly Progress Analysis",
            )
            st.plotly_chart(fig_line, width="stretch")

    # Charts Row 3: Task Completion by Difficulty + Recent Student Activities
    col_diff, col_act = st.columns([1.05, 1.15])
    with col_diff:
        with st.container(border=True):
            fig_diff = plotly_difficulty_comparison(
                ctx["diff_df"],
                title="Task Completion by Difficulty",
            )
            st.plotly_chart(fig_diff, width="stretch")

    with col_act:
        with st.container(border=True):
            st.markdown('<div class="section-title">Recent Student Activities</div>', unsafe_allow_html=True)
            recent_df = ctx["recent_df"]
            if recent_df.empty:
                st.info("No recent activities found in the selected date window.")
            else:
                display_recent = recent_df.rename(
                    columns={
                        "date": "Date",
                        "student_name": "Student",
                        "category": "Type",
                        "activity": "Activity",
                        "status": "Status",
                    }
                )[["Date", "Student", "Type", "Activity", "Status"]]
                st.dataframe(display_recent, hide_index=True, height=305)


# ----------------------------------------------------------------------
# Page 2: Student Management
# ----------------------------------------------------------------------
def render_student_management(dm: DataManager, ctx: Dict[str, Any]) -> None:
    render_page_header(
        "Student Management",
        "Register interns, inspect individual profiles, filter by progress status, and maintain student records.",
        f"{len(ctx['all_student_progress_df'])} Registered Students",
    )

    prog_df = ctx["all_student_progress_df"].copy()

    # Search and Status Filter Bar
    f1, f2 = st.columns([2, 1])
    with f1:
        search_q = st.text_input(
            "Search Students by Name or ID",
            placeholder="e.g. Dharshan or DAS015035",
            key="stu_search",
        ).strip().lower()
    with f2:
        status_opts = ["All", "On Track", "Completed", "Needs Attention", "At Risk", "No Tasks"]
        status_filter = st.selectbox("Filter by Progress Status", status_opts, key="stu_status_filter")

    filtered = prog_df.copy()
    if search_q:
        filtered = filtered[
            filtered["student_name"].str.lower().str.contains(search_q, na=False)
            | filtered["student_id"].str.lower().str.contains(search_q, na=False)
        ]
    if status_filter != "All":
        filtered = filtered[filtered["current_status"] == status_filter]

    with st.container(border=True):
        st.markdown('<div class="section-title">Registered Students Directory</div>', unsafe_allow_html=True)
        if filtered.empty:
            st.warning("No students match the current search and status filters.")
        else:
            disp = filtered[
                [
                    "student_id",
                    "student_name",
                    "email",
                    "start_date",
                    "end_date",
                    "total_tasks",
                    "completed_tasks",
                    "completion_rate",
                    "avg_score",
                    "current_status",
                ]
            ].rename(
                columns={
                    "student_id": "Student ID",
                    "student_name": "Student Name",
                    "email": "Email",
                    "start_date": "Start Date",
                    "end_date": "End Date",
                    "total_tasks": "Assigned Tasks",
                    "completed_tasks": "Completed Tasks",
                    "completion_rate": "Completion %",
                    "avg_score": "Avg Score %",
                    "current_status": "Current Status",
                }
            )
            st.dataframe(disp, hide_index=True)

    tab_profile, tab_add, tab_edit = st.tabs(
        ["Individual Student Profile", "Add New Student", "Edit / Delete Student"]
    )

    with tab_profile:
        if prog_df.empty:
            st.info("No students registered yet.")
        else:
            options = [
                f"{r['student_id']} — {r['student_name']}"
                for _, r in prog_df.iterrows()
            ]
            selected_label = st.selectbox("Select Student Profile", options, key="profile_selector")
            selected_sid = selected_label.split(" — ")[0]
            s_row = prog_df[prog_df["student_id"] == selected_sid].iloc[0]

            with st.container(border=True):
                p_head1, p_head2 = st.columns([3, 1])
                with p_head1:
                    st.subheader(f"{s_row['student_name']} ({s_row['student_id']})")
                    st.caption(
                        f"Email: {s_row['email']}  |  Track: {s_row['track']}  |  "
                        f"Mentor: {s_row['mentor']}  |  Term: {s_row['start_date']} to {s_row['end_date']}"
                    )
                with p_head2:
                    st.markdown(
                        f"<div style='text-align:right;padding-top:0.5rem'>{status_badge_html(s_row['current_status'])}</div>",
                        unsafe_allow_html=True,
                    )

                m1, m2, m3, m4, m5 = st.columns(5)
                m1.metric("Assigned Tasks", int(s_row["total_tasks"]))
                m2.metric("Completed", int(s_row["completed_tasks"]))
                m3.metric("Completion %", f"{s_row['completion_rate']:.1f}%")
                m4.metric("Avg Score", f"{s_row['avg_score']:.1f}%")
                m5.metric(
                    "Milestones",
                    f"{int(s_row['milestones_achieved'])}/{int(s_row['milestones_total'])}",
                )
                st.progress(min(max(float(s_row["completion_rate"]) / 100.0, 0.0), 1.0))

            s_tasks = ctx["raw_tasks"][ctx["raw_tasks"]["student_id"] == selected_sid]
            s_miles = ctx["raw_milestones"][ctx["raw_milestones"]["student_id"] == selected_sid]

            pc1, pc2 = st.columns([1, 1.25])
            with pc1:
                with st.container(border=True):
                    st.plotly_chart(
                        plotly_student_profile_chart(s_tasks, s_row["student_name"]),
                        width="stretch",
                    )
            with pc2:
                with st.container(border=True):
                    st.markdown('<div class="section-title">Milestone Achievements</div>', unsafe_allow_html=True)
                    if s_miles.empty:
                        st.info("No milestones found.")
                    else:
                        st.dataframe(
                            s_miles[["milestone_name", "status", "target_date", "achieved_date"]].rename(
                                columns={
                                    "milestone_name": "Milestone",
                                    "status": "Status",
                                    "target_date": "Target Date",
                                    "achieved_date": "Achieved Date",
                                }
                            ),
                            hide_index=True,
                            height=275,
                        )

            with st.container(border=True):
                st.markdown('<div class="section-title">Assigned Tasks</div>', unsafe_allow_html=True)
                if s_tasks.empty:
                    st.info("No tasks assigned to this student.")
                else:
                    st.dataframe(
                        s_tasks[["task_id", "title", "difficulty", "status", "deadline", "completed_date"]].rename(
                            columns={
                                "task_id": "Task ID",
                                "title": "Title",
                                "difficulty": "Difficulty",
                                "status": "Status",
                                "deadline": "Deadline",
                                "completed_date": "Completed Date",
                            }
                        ),
                        hide_index=True,
                    )

    with tab_add:
        with st.container(border=True):
            st.markdown('<div class="section-title">Register New Intern</div>', unsafe_allow_html=True)
            with st.form("add_student_form", clear_on_submit=True):
                c1, c2 = st.columns(2)
                new_sid = c1.text_input("Student ID *", placeholder="e.g. DAS015045")
                new_name = c2.text_input("Student Name *", placeholder="e.g. Karthik Subramanian")
                c3, c4 = st.columns(2)
                new_email = c3.text_input("Email *", placeholder="e.g. karthik.s@dataalcott.in")
                new_track = c4.selectbox("Internship Track", STUDENT_TRACKS)
                c5, c6, c7 = st.columns(3)
                new_mentor = c5.text_input("Assigned Mentor", value="Dr. Arvind Krishnan")
                new_start = c6.date_input("Start Date", value=date(2026, 9, 1))
                new_end = c7.date_input("End Date", value=date(2026, 12, 31))

                submitted = st.form_submit_button("Add Student", type="primary")
                if submitted:
                    try:
                        created_id = dm.add_student(
                            student_id=new_sid,
                            student_name=new_name,
                            email=new_email,
                            start_date=new_start,
                            end_date=new_end,
                            track=new_track,
                            mentor=new_mentor,
                        )
                        st.success(f"Student '{created_id}' registered and default milestones initialized.")
                        st.rerun()
                    except ValidationError as exc:
                        st.error(str(exc))

    with tab_edit:
        if prog_df.empty:
            st.info("No student records available to edit.")
        else:
            raw_students = ctx["raw_students"]
            edit_opts = [
                f"{r['student_id']} — {r['student_name']}"
                for _, r in raw_students.iterrows()
            ]
            chosen = st.selectbox("Select Student to Edit or Delete", edit_opts, key="edit_stu_sel")
            chosen_sid = chosen.split(" — ")[0]
            cur = raw_students[raw_students["student_id"] == chosen_sid].iloc[0]

            with st.container(border=True):
                with st.form("edit_student_form"):
                    c1, c2 = st.columns(2)
                    e_name = c1.text_input("Student Name *", value=cur["student_name"])
                    e_email = c2.text_input("Email *", value=cur["email"])
                    c3, c4 = st.columns(2)
                    track_idx = STUDENT_TRACKS.index(cur["track"]) if cur["track"] in STUDENT_TRACKS else 0
                    e_track = c3.selectbox("Track", STUDENT_TRACKS, index=track_idx)
                    e_mentor = c4.text_input("Mentor", value=cur["mentor"])
                    c5, c6, c7 = st.columns(3)
                    e_start = c5.date_input(
                        "Start Date",
                        value=parse_iso_date(cur["start_date"]) or date(2026, 9, 1),
                    )
                    e_end = c6.date_input(
                        "End Date",
                        value=parse_iso_date(cur["end_date"]) or date(2026, 12, 31),
                    )
                    reg_statuses = ["Active", "Completed", "On Hold"]
                    st_idx = reg_statuses.index(cur["status"]) if cur["status"] in reg_statuses else 0
                    e_status = c7.selectbox("Account Status", reg_statuses, index=st_idx)

                    if st.form_submit_button("Save Changes", type="primary"):
                        try:
                            dm.update_student(
                                student_id=chosen_sid,
                                student_name=e_name,
                                email=e_email,
                                start_date=e_start,
                                end_date=e_end,
                                track=e_track,
                                mentor=e_mentor,
                                status=e_status,
                            )
                            st.success(f"Updated record for {chosen_sid}.")
                            st.rerun()
                        except ValidationError as exc:
                            st.error(str(exc))

            with st.container(border=True):
                st.markdown('<div class="section-title">Delete Student Record</div>', unsafe_allow_html=True)
                st.warning(
                    f"Deleting **{cur['student_name']} ({chosen_sid})** permanently removes their tasks, submissions, and milestones."
                )
                confirm_del = st.checkbox(
                    f"I confirm deleting {chosen_sid} and all associated records",
                    key="confirm_stu_del",
                )
                if st.button("Delete Student", type="secondary", disabled=not confirm_del):
                    try:
                        dm.delete_student(chosen_sid)
                        st.success(f"Student {chosen_sid} deleted.")
                        st.rerun()
                    except ValidationError as exc:
                        st.error(str(exc))


# ----------------------------------------------------------------------
# Page 3: Task Management
# ----------------------------------------------------------------------
def render_task_management(dm: DataManager, ctx: Dict[str, Any]) -> None:
    render_page_header(
        "Task Management & Deadline Monitor",
        "Assign tasks, update status & scores, monitor approaching deadlines, and manage deliverables.",
        f"{len(ctx['raw_tasks'])} Total Tasks",
    )

    tasks_df = ctx["raw_tasks"].copy()
    students_df = ctx["raw_students"].copy()
    subs_df = ctx["raw_submissions"].copy()
    deadline_df = get_deadline_monitor(tasks_df, students_df)

    # Deadline Urgency Strip
    u1, u2, u3, u4 = st.columns(4)
    overdue_cnt = int((deadline_df["urgency"] == "Overdue").sum()) if not deadline_df.empty else 0
    due_soon_cnt = int((deadline_df["urgency"] == "Due Soon").sum()) if not deadline_df.empty else 0
    upcoming_cnt = int((deadline_df["urgency"] == "Upcoming").sum()) if not deadline_df.empty else 0
    done_cnt = int((deadline_df["urgency"] == "Completed").sum()) if not deadline_df.empty else 0

    with u1:
        render_kpi_card("Overdue Tasks", str(overdue_cnt), "Past deadline & incomplete", "kpi-accent-red")
    with u2:
        render_kpi_card("Due Within 7 Days", str(due_soon_cnt), "Immediate follow-up window", "kpi-accent-amber")
    with u3:
        render_kpi_card("Upcoming Tasks", str(upcoming_cnt), "Scheduled > 7 days ahead", "kpi-accent-blue")
    with u4:
        render_kpi_card("Completed Tasks", str(done_cnt), "Delivered & signed off", "kpi-accent-green")

    st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

    tab_list, tab_add, tab_edit = st.tabs(
        ["Task Directory & Deadlines", "Assign New Task", "Edit / Update / Delete Task"]
    )

    with tab_list:
        f1, f2, f3, f4 = st.columns(4)
        stu_opts = ["All Students"] + [
            f"{r['student_id']} — {r['student_name']}" for _, r in students_df.iterrows()
        ]
        sel_stu = f1.selectbox("Filter Student", stu_opts, key="tsk_stu_filter")
        sel_status = f2.selectbox("Filter Status", ["All"] + TASK_STATUSES, key="tsk_st_filter")
        sel_diff = f3.selectbox("Filter Difficulty", ["All"] + TASK_DIFFICULTIES, key="tsk_diff_filter")
        sel_urg = f4.selectbox(
            "Filter Deadline Urgency",
            ["All", "Overdue", "Due Soon", "Upcoming", "Completed"],
            key="tsk_urg_filter",
        )

        view_df = deadline_df.copy()
        if sel_stu != "All Students":
            view_df = view_df[view_df["student_id"] == sel_stu.split(" — ")[0]]
        if sel_status != "All":
            view_df = view_df[view_df["status"] == sel_status]
        if sel_diff != "All":
            view_df = view_df[view_df["difficulty"] == sel_diff]
        if sel_urg != "All":
            view_df = view_df[view_df["urgency"] == sel_urg]

        with st.container(border=True):
            if view_df.empty:
                st.info("No tasks match the selected filters.")
            else:
                st.dataframe(
                    view_df.rename(
                        columns={
                            "task_id": "Task ID",
                            "title": "Task Title",
                            "student_id": "Student ID",
                            "student_name": "Student",
                            "difficulty": "Difficulty",
                            "status": "Status",
                            "deadline": "Deadline",
                            "days_remaining": "Days Left",
                            "urgency": "Deadline Monitor",
                        }
                    ),
                    hide_index=True,
                )

    with tab_add:
        if students_df.empty:
            st.warning("Please register at least one student before creating tasks.")
        else:
            with st.container(border=True):
                st.markdown('<div class="section-title">Create & Assign New Task</div>', unsafe_allow_html=True)
                with st.form("add_task_form", clear_on_submit=True):
                    c1, c2 = st.columns([2, 1])
                    t_title = c1.text_input("Task Title *", placeholder="e.g. Feature Selection & Ablation Study")
                    stu_choices = [f"{r['student_id']} — {r['student_name']}" for _, r in students_df.iterrows()]
                    t_stu = c2.selectbox("Assign To Student *", stu_choices)
                    t_desc = st.text_area(
                        "Task Description",
                        placeholder="Describe expected deliverable, acceptance criteria, and dataset scope...",
                    )
                    c3, c4, c5, c6 = st.columns(4)
                    t_diff = c3.selectbox("Difficulty", TASK_DIFFICULTIES, index=1)
                    t_status = c4.selectbox("Initial Status", TASK_STATUSES, index=0)
                    t_assigned = c5.date_input("Assigned Date", value=date.today())
                    t_deadline = c6.date_input("Deadline", value=date.today() + timedelta(days=10))

                    c7, c8 = st.columns([1, 2])
                    t_include_score = c7.checkbox("Record initial evaluation score", value=False)
                    t_score = c7.number_input("Score (0–100)", min_value=0.0, max_value=100.0, value=85.0, step=1.0)
                    t_remarks = c8.text_input("Mentor Remarks (optional)", placeholder="Evaluation notes...")

                    if st.form_submit_button("Assign Task", type="primary"):
                        try:
                            tid = dm.add_task(
                                title=t_title,
                                description=t_desc,
                                student_id=t_stu.split(" — ")[0],
                                difficulty=t_diff,
                                status=t_status,
                                assigned_date=t_assigned,
                                deadline=t_deadline,
                                score=t_score if t_include_score else None,
                                remarks=t_remarks,
                            )
                            st.success(f"Task '{tid}' assigned successfully.")
                            st.rerun()
                        except ValidationError as exc:
                            st.error(str(exc))

    with tab_edit:
        if tasks_df.empty:
            st.info("No tasks available to edit.")
        else:
            name_map = dict(zip(students_df["student_id"], students_df["student_name"]))
            task_opts = [
                f"{r['task_id']} — {r['title']} ({name_map.get(r['student_id'], r['student_id'])})"
                for _, r in tasks_df.iterrows()
            ]
            sel_task = st.selectbox("Select Task to Edit or Delete", task_opts, key="edit_task_sel")
            tid = sel_task.split(" — ")[0]
            cur_t = tasks_df[tasks_df["task_id"] == tid].iloc[0]
            cur_sub = subs_df[subs_df["task_id"] == tid]
            existing_score = (
                float(cur_sub["score"].dropna().iloc[0])
                if not cur_sub.empty and cur_sub["score"].notna().any()
                else 85.0
            )
            has_existing_score = not cur_sub.empty and cur_sub["score"].notna().any()
            existing_remarks = cur_sub["remarks"].iloc[0] if not cur_sub.empty else ""

            with st.container(border=True):
                with st.form("edit_task_form"):
                    c1, c2 = st.columns([2, 1])
                    e_title = c1.text_input("Task Title *", value=cur_t["title"])
                    stu_choices = [f"{r['student_id']} — {r['student_name']}" for _, r in students_df.iterrows()]
                    stu_idx = next(
                        (i for i, opt in enumerate(stu_choices) if opt.startswith(cur_t["student_id"])),
                        0,
                    )
                    e_stu = c2.selectbox("Assigned Student", stu_choices, index=stu_idx)
                    e_desc = st.text_area("Description", value=cur_t["description"])

                    c3, c4, c5, c6 = st.columns(4)
                    e_diff = c3.selectbox("Difficulty", TASK_DIFFICULTIES, index=TASK_DIFFICULTIES.index(cur_t["difficulty"]))
                    e_status = c4.selectbox("Status", TASK_STATUSES, index=TASK_STATUSES.index(cur_t["status"]))
                    e_assigned = c5.date_input(
                        "Assigned Date",
                        value=parse_iso_date(cur_t["assigned_date"]) or date.today(),
                    )
                    e_deadline = c6.date_input(
                        "Deadline",
                        value=parse_iso_date(cur_t["deadline"]) or date.today(),
                    )

                    c7, c8 = st.columns([1, 2])
                    e_set_score = c7.checkbox("Save / Update Evaluation Score", value=has_existing_score)
                    e_score = c7.number_input("Evaluation Score", min_value=0.0, max_value=100.0, value=existing_score, step=1.0)
                    e_remarks = c8.text_input("Submission Remarks", value=existing_remarks)

                    if st.form_submit_button("Update Task", type="primary"):
                        try:
                            dm.update_task(
                                task_id=tid,
                                title=e_title,
                                description=e_desc,
                                student_id=e_stu.split(" — ")[0],
                                difficulty=e_diff,
                                status=e_status,
                                assigned_date=e_assigned,
                                deadline=e_deadline,
                                score=e_score if e_set_score else None,
                                remarks=e_remarks,
                            )
                            st.success(f"Task '{tid}' updated and synced.")
                            st.rerun()
                        except ValidationError as exc:
                            st.error(str(exc))

            with st.container(border=True):
                confirm_t_del = st.checkbox(f"Confirm permanent deletion of task {tid}", key="confirm_tsk_del")
                if st.button("Delete Task", disabled=not confirm_t_del):
                    try:
                        dm.delete_task(tid)
                        st.success(f"Task {tid} deleted.")
                        st.rerun()
                    except ValidationError as exc:
                        st.error(str(exc))


# ----------------------------------------------------------------------
# Page 4: Progress Tracking & Milestones
# ----------------------------------------------------------------------
def render_progress_and_milestones(dm: DataManager, ctx: Dict[str, Any]) -> None:
    render_page_header(
        "Progress Tracking & Milestone Management",
        "Individual completion rates via (Completed Tasks / Total Assigned Tasks) × 100 and milestone verification.",
        "Live Progress Engine",
    )

    prog_df = ctx["all_student_progress_df"]
    kpis = ctx["all_kpis"]
    miles_df = ctx["raw_milestones"]
    students_df = ctx["raw_students"]

    st.info(
        f"**Cohort Progress Summary:** Overall Completion Rate = "
        f"({kpis['completed_tasks']} Completed / {kpis['total_tasks']} Total Tasks) × 100 = "
        f"**{kpis['overall_completion_rate']:.1f}%**  |  "
        f"In Progress: **{kpis['in_progress_tasks']}**  |  "
        f"Pending (Remaining): **{kpis['pending_tasks']}**  |  "
        f"Cohort Avg Score: **{kpis['avg_performance_score']:.1f}%**"
    )

    tab_prog, tab_miles = st.tabs(["Individual Progress Tracker", "Milestone Management"])

    with tab_prog:
        if prog_df.empty:
            st.info("No student progress records available.")
        else:
            sorted_prog = prog_df.sort_values(by="completion_rate", ascending=False)
            for idx in range(0, len(sorted_prog), 2):
                cols = st.columns(2)
                for j in range(2):
                    if idx + j >= len(sorted_prog):
                        continue
                    r = sorted_prog.iloc[idx + j]
                    rate = float(r["completion_rate"])
                    if rate >= 75:
                        bar_color = "#10B981"
                    elif rate >= ctx["threshold"]:
                        bar_color = "#2563EB"
                    else:
                        bar_color = "#EF4444"

                    with cols[j]:
                        st.markdown(
                            f"""
                            <div class="prog-card">
                                <div style="display:flex;justify-content:space-between;align-items:center;">
                                    <div>
                                        <strong style="color:#0F172A;font-size:0.98rem;">{html.escape(r['student_name'])}</strong>
                                        <span style="color:#64748B;font-size:0.82rem;"> · {html.escape(r['student_id'])} · {html.escape(r['track'])}</span>
                                    </div>
                                    {status_badge_html(r['current_status'])}
                                </div>
                                <div class="prog-bar-track">
                                    <div class="prog-bar-fill" style="width:{min(rate, 100.0):.1f}%;background:{bar_color};"></div>
                                </div>
                                <div style="display:flex;justify-content:space-between;font-size:0.8rem;color:#475569;flex-wrap:wrap;gap:0.4rem;">
                                    <span><b>Completion:</b> {rate:.1f}% ({int(r['completed_tasks'])}/{int(r['total_tasks'])})</span>
                                    <span><b>In Progress:</b> {int(r['in_progress_tasks'])}</span>
                                    <span><b>Pending:</b> {int(r['pending_tasks'])}</span>
                                    <span><b>Score:</b> {r['avg_score']:.1f}%</span>
                                    <span><b>Milestones:</b> {int(r['milestones_achieved'])}/{int(r['milestones_total'])}</span>
                                </div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

    with tab_miles:
        name_map = dict(zip(students_df["student_id"], students_df["student_name"])) if not students_df.empty else {}
        m_view = miles_df.copy()
        if not m_view.empty:
            m_view["student_name"] = m_view["student_id"].map(name_map).fillna(m_view["student_id"])

        mf1, mf2 = st.columns(2)
        m_stu_opts = ["All Students"] + [
            f"{r['student_id']} — {r['student_name']}" for _, r in students_df.iterrows()
        ]
        sel_m_stu = mf1.selectbox("Filter by Student", m_stu_opts, key="m_stu_filter")
        sel_m_status = mf2.selectbox("Filter by Milestone Status", ["All"] + MILESTONE_STATUSES, key="m_st_filter")

        if sel_m_stu != "All Students":
            m_view = m_view[m_view["student_id"] == sel_m_stu.split(" — ")[0]]
        if sel_m_status != "All":
            m_view = m_view[m_view["status"] == sel_m_status]

        with st.container(border=True):
            st.markdown('<div class="section-title">Milestone Status & Achievement Dates</div>', unsafe_allow_html=True)
            if m_view.empty:
                st.info("No milestones match the selected filter.")
            else:
                st.dataframe(
                    m_view[
                        [
                            "milestone_id",
                            "student_id",
                            "student_name",
                            "milestone_name",
                            "status",
                            "target_date",
                            "achieved_date",
                            "notes",
                        ]
                    ].rename(
                        columns={
                            "milestone_id": "Milestone ID",
                            "student_id": "Student ID",
                            "student_name": "Student",
                            "milestone_name": "Milestone",
                            "status": "Status",
                            "target_date": "Target Date",
                            "achieved_date": "Achieved Date",
                            "notes": "Notes",
                        }
                    ),
                    hide_index=True,
                )

        mu_col, ma_col = st.columns(2)
        with mu_col:
            with st.container(border=True):
                st.markdown('<div class="section-title">Update Milestone Status</div>', unsafe_allow_html=True)
                if miles_df.empty:
                    st.info("No milestones to update.")
                else:
                    m_opts = [
                        f"{r['milestone_id']} — {r['student_id']} ({name_map.get(r['student_id'], '')}) · {r['milestone_name']}"
                        for _, r in miles_df.iterrows()
                    ]
                    chosen_m = st.selectbox("Select Milestone", m_opts, key="upd_milestone_sel")
                    mid = chosen_m.split(" — ")[0]
                    cur_m = miles_df[miles_df["milestone_id"] == mid].iloc[0]
                    with st.form("update_milestone_form"):
                        nm_status = st.selectbox(
                            "Status",
                            MILESTONE_STATUSES,
                            index=MILESTONE_STATUSES.index(cur_m["status"]),
                        )
                        c1, c2 = st.columns(2)
                        nm_target = c1.date_input(
                            "Target Date",
                            value=parse_iso_date(cur_m["target_date"]) or date.today(),
                        )
                        nm_ach = c2.date_input(
                            "Achieved Date (if Achieved)",
                            value=parse_iso_date(cur_m["achieved_date"]) or date.today(),
                        )
                        nm_notes = st.text_input("Notes", value=cur_m["notes"])
                        if st.form_submit_button("Save Milestone Update", type="primary"):
                            try:
                                dm.update_milestone(
                                    milestone_id=mid,
                                    status=nm_status,
                                    target_date=nm_target,
                                    achieved_date=nm_ach if nm_status == "Achieved" else None,
                                    notes=nm_notes,
                                )
                                st.success(f"Milestone {mid} updated.")
                                st.rerun()
                            except ValidationError as exc:
                                st.error(str(exc))

        with ma_col:
            with st.container(border=True):
                st.markdown('<div class="section-title">Add Milestone Entry</div>', unsafe_allow_html=True)
                if students_df.empty:
                    st.info("Register a student first.")
                else:
                    with st.form("add_milestone_form", clear_on_submit=True):
                        am_stu = st.selectbox(
                            "Student",
                            [f"{r['student_id']} — {r['student_name']}" for _, r in students_df.iterrows()],
                        )
                        am_name = st.selectbox("Milestone Stage", MILESTONE_NAMES)
                        c1, c2 = st.columns(2)
                        am_status = c1.selectbox("Status", MILESTONE_STATUSES)
                        am_target = c2.date_input("Target Date", value=date.today() + timedelta(days=14))
                        am_notes = st.text_input("Notes", placeholder="Evaluation comments...")
                        if st.form_submit_button("Add Milestone", type="primary"):
                            try:
                                new_mid = dm.add_milestone(
                                    student_id=am_stu.split(" — ")[0],
                                    milestone_name=am_name,
                                    status=am_status,
                                    target_date=am_target,
                                    notes=am_notes,
                                )
                                st.success(f"Milestone '{new_mid}' created.")
                                st.rerun()
                            except ValidationError as exc:
                                st.error(str(exc))


# ----------------------------------------------------------------------
# Page 5: Analytics & At-Risk Identification
# ----------------------------------------------------------------------
def render_analytics_and_at_risk(ctx: Dict[str, Any]) -> None:
    render_page_header(
        "Analytics, Rankings & At-Risk Detection",
        "Interactive Plotly insights, downloadable Matplotlib charts, student rankings, and threshold-based risk alerts.",
        f"At-Risk Threshold: {ctx['threshold']:.0f}%",
    )

    tab_viz, tab_risk, tab_exp = st.tabs(
        [
            "Interactive Analytics & Matplotlib Downloads",
            "At-Risk Student Identification",
            "Experimental Pace Projection",
        ]
    )

    with tab_viz:
        ranking_df = ctx["ranking_df"]
        monthly_df = ctx["monthly_df"]

        with st.container(border=True):
            st.markdown('<div class="section-title">Student Performance Ranking Leaderboard</div>', unsafe_allow_html=True)
            if ranking_df.empty:
                st.info("No student records available.")
            else:
                st.dataframe(
                    ranking_df[
                        [
                            "rank",
                            "student_id",
                            "student_name",
                            "track",
                            "completed_tasks",
                            "total_tasks",
                            "completion_rate",
                            "avg_score",
                            "performance_index",
                            "current_status",
                        ]
                    ].rename(
                        columns={
                            "rank": "Rank",
                            "student_id": "Student ID",
                            "student_name": "Student Name",
                            "track": "Track",
                            "completed_tasks": "Completed",
                            "total_tasks": "Total Tasks",
                            "completion_rate": "Completion %",
                            "avg_score": "Avg Score %",
                            "performance_index": "Composite Index",
                            "current_status": "Status",
                        }
                    ),
                    hide_index=True,
                )

        v1, v2 = st.columns(2)
        with v1:
            with st.container(border=True):
                st.plotly_chart(
                    plotly_task_status_pie(ctx["status_df"], "Task Status Distribution (Pie)"),
                    width="stretch",
                )
        with v2:
            with st.container(border=True):
                st.plotly_chart(
                    plotly_completion_donut(
                        ctx["kpis"]["overall_completion_rate"],
                        ctx["kpis"]["completed_tasks"],
                        ctx["kpis"]["pending_tasks"],
                        "Completion Percentage (Donut)",
                    ),
                    width="stretch",
                )

        v3, v4 = st.columns(2)
        with v3:
            with st.container(border=True):
                st.plotly_chart(
                    plotly_weekly_progress_line(ctx["weekly_df"], "Weekly Progress Trend"),
                    width="stretch",
                )
        with v4:
            with st.container(border=True):
                st.plotly_chart(
                    plotly_difficulty_comparison(ctx["diff_df"], "Difficulty Comparison"),
                    width="stretch",
                )

        with st.container(border=True):
            st.markdown('<div class="section-title">Monthly Analytics Summary</div>', unsafe_allow_html=True)
            if monthly_df.empty:
                st.info("No monthly data available in selected date filter.")
            else:
                st.dataframe(
                    monthly_df.rename(
                        columns={
                            "month": "Month",
                            "tasks_assigned": "Tasks Assigned",
                            "tasks_completed": "Tasks Completed",
                            "submissions_logged": "Submissions Logged",
                            "avg_score": "Avg Evaluation Score (%)",
                        }
                    ),
                    hide_index=True,
                )

        # Downloadable Matplotlib Figures Section
        with st.container(border=True):
            st.markdown(
                '<div class="section-title">Downloadable High-Resolution Matplotlib Visualizations (PNG)</div>',
                unsafe_allow_html=True,
            )
            chart_specs = [
                (
                    "Task Status Pie Chart",
                    "task_status_pie.png",
                    mpl_task_status_pie(ctx["status_df"]),
                ),
                (
                    "Completion Donut Chart",
                    "completion_donut.png",
                    mpl_completion_donut(
                        ctx["kpis"]["overall_completion_rate"],
                        ctx["kpis"]["completed_tasks"],
                        ctx["kpis"]["pending_tasks"],
                    ),
                ),
                (
                    "Student Performance Bar Chart",
                    "student_performance_bar.png",
                    mpl_student_performance_bar(ranking_df),
                ),
                (
                    "Weekly Progress Line Chart",
                    "weekly_progress_line.png",
                    mpl_weekly_progress_line(ctx["weekly_df"]),
                ),
                (
                    "Task Difficulty Comparison Chart",
                    "difficulty_comparison.png",
                    mpl_difficulty_comparison(ctx["diff_df"]),
                ),
            ]
            dl_cols = st.columns(3)
            for idx, (label, fname, png_bytes) in enumerate(chart_specs):
                with dl_cols[idx % 3]:
                    st.image(png_bytes, caption=label)
                    st.download_button(
                        label=f"Download {label}",
                        data=png_bytes,
                        file_name=fname,
                        mime="image/png",
                        key=f"dl_mpl_{idx}",
                    )

    with tab_risk:
        at_risk_df = ctx["at_risk_df"]
        r1, r2, r3 = st.columns(3)
        with r1:
            render_kpi_card(
                "Configured Threshold",
                f"{ctx['threshold']:.0f}%",
                "Adjust in sidebar settings",
                "kpi-accent-navy",
            )
        with r2:
            render_kpi_card(
                "Students At Risk",
                str(len(at_risk_df)),
                "Completion rate below threshold",
                "kpi-accent-red" if len(at_risk_df) > 0 else "kpi-accent-green",
            )
        with r3:
            high_cnt = (
                int((at_risk_df["risk_severity"] == "High").sum())
                if not at_risk_df.empty
                else 0
            )
            render_kpi_card(
                "High Severity Cases",
                str(high_cnt),
                "Multiple overdue or <50% threshold",
                "kpi-accent-amber",
            )

        st.markdown("<div style='height:0.65rem'></div>", unsafe_allow_html=True)

        with st.container(border=True):
            st.markdown('<div class="section-title">At-Risk Student Roster & Improvement Recommendations</div>', unsafe_allow_html=True)
            if at_risk_df.empty:
                st.success(
                    f"All students meet or exceed the {ctx['threshold']:.0f}% completion threshold."
                )
            else:
                st.dataframe(
                    at_risk_df[
                        [
                            "student_id",
                            "student_name",
                            "completion_rate",
                            "pending_tasks",
                            "overdue_tasks",
                            "avg_score",
                            "risk_severity",
                            "recommendations",
                        ]
                    ].rename(
                        columns={
                            "student_id": "Student ID",
                            "student_name": "Student Name",
                            "completion_rate": "Completion %",
                            "pending_tasks": "Pending Tasks",
                            "overdue_tasks": "Overdue Tasks",
                            "avg_score": "Avg Score %",
                            "risk_severity": "Severity",
                            "recommendations": "Suggested Improvement Recommendations",
                        }
                    ),
                    hide_index=True,
                )

    with tab_exp:
        st.warning(
            "**[Experimental Feature — Linear Velocity Extrapolation]**\n\n"
            "This table uses deterministic arithmetic (`completed_tasks / elapsed_weeks`) to extrapolate "
            "a student's linear completion pace through their internship end date. It is **not** an AI/ML "
            "prediction and has important limitations: it assumes constant weekly task velocity, ignores "
            "differences in task difficulty (Beginner vs. Advanced), and does not account for mentor "
            "review turnaround or holidays."
        )
        proj_df = experimental_pace_projection(ctx["all_student_progress_df"])
        with st.container(border=True):
            st.dataframe(
                proj_df.rename(
                    columns={
                        "student_id": "Student ID",
                        "student_name": "Student Name",
                        "current_completion_pct": "Current Completion %",
                        "weekly_pace_tasks": "Observed Pace (Tasks/Wk)",
                        "weeks_remaining": "Weeks Remaining",
                        "projected_completion_pct": "Linear Projected %",
                        "pace_outlook": "Pace Outlook",
                    }
                ),
                hide_index=True,
            )


# ----------------------------------------------------------------------
# Page 6: Reports & Data Export
# ----------------------------------------------------------------------
def render_reports_and_export(dm: DataManager, ctx: Dict[str, Any]) -> None:
    render_page_header(
        "Reports & Data Export Center",
        "Generate executive PDF reports (ReportLab), formatted Excel workbooks (OpenPyXL), and CSV exports.",
        "PDF · XLSX · CSV",
    )

    prog_df = ctx["all_student_progress_df"]
    tasks_df = ctx["filtered_tasks"]
    subs_df = ctx["filtered_submissions"]
    miles_df = ctx["raw_milestones"]
    students_df = ctx["raw_students"]
    kpis = ctx["kpis"]
    ranking_df = ctx["ranking_df"]
    status_df = ctx["status_df"]
    diff_df = ctx["diff_df"]
    weekly_df = ctx["weekly_df"]
    at_risk_df = ctx["at_risk_df"]
    monthly_df = ctx["monthly_df"]

    save_local = st.checkbox("Also save generated reports into the project `reports/` directory", value=True)

    st.markdown('<div class="section-title">1. PDF Report Suite (ReportLab)</div>', unsafe_allow_html=True)

    # Report 1: Individual Student Progress Report
    with st.container(border=True):
        c1, c2 = st.columns([2, 1])
        with c1:
            st.markdown("**Individual Student Progress Report**")
            st.caption("Includes student KPIs, completion donut chart, assigned task register, and milestone table.")
            if not prog_df.empty:
                stu_opts = [f"{r['student_id']} — {r['student_name']}" for _, r in prog_df.iterrows()]
                rep_stu = st.selectbox("Choose Student for Individual PDF", stu_opts, key="rep_stu_sel")
                rep_sid = rep_stu.split(" — ")[0]
            else:
                rep_sid = ""
        with c2:
            if rep_sid:
                s_row = prog_df[prog_df["student_id"] == rep_sid].iloc[0]
                s_tasks = ctx["raw_tasks"][ctx["raw_tasks"]["student_id"] == rep_sid]
                s_miles = miles_df[miles_df["student_id"] == rep_sid]
                ind_pdf = generate_individual_student_pdf(s_row, s_tasks, s_miles)
                fname = f"individual_progress_{rep_sid}.pdf"
                if st.download_button(
                    "Download Individual PDF",
                    data=ind_pdf,
                    file_name=fname,
                    mime="application/pdf",
                    key="dl_ind_pdf",
                ):
                    if save_local:
                        save_report_file(fname, ind_pdf)

    # Reports 2 to 5 Grid
    r_col1, r_col2 = st.columns(2)
    with r_col1:
        with st.container(border=True):
            st.markdown("**Overall Internship Performance Report**")
            st.caption("Cohort KPI summary, student performance comparison chart, status pie, and leaderboard.")
            overall_pdf = generate_overall_performance_pdf(kpis, ranking_df, status_df, diff_df)
            if st.download_button(
                "Download Overall Performance PDF",
                data=overall_pdf,
                file_name="overall_internship_performance.pdf",
                mime="application/pdf",
                key="dl_overall_pdf",
            ):
                if save_local:
                    save_report_file("overall_internship_performance.pdf", overall_pdf)

        with st.container(border=True):
            st.markdown("**At-Risk Student Report**")
            st.caption(f"Students below {ctx['threshold']:.0f}% completion with pending counts and action plans.")
            risk_pdf = generate_at_risk_pdf(at_risk_df, ctx["threshold"], kpis["total_students"])
            if st.download_button(
                "Download At-Risk Report PDF",
                data=risk_pdf,
                file_name="at_risk_students_report.pdf",
                mime="application/pdf",
                key="dl_risk_pdf",
            ):
                if save_local:
                    save_report_file("at_risk_students_report.pdf", risk_pdf)

    with r_col2:
        with st.container(border=True):
            st.markdown("**Task Completion Report**")
            st.caption("Task status KPIs, difficulty stacked chart, and full task assignment register.")
            task_pdf = generate_task_completion_pdf(tasks_df, students_df, status_df, diff_df)
            if st.download_button(
                "Download Task Completion PDF",
                data=task_pdf,
                file_name="task_completion_report.pdf",
                mime="application/pdf",
                key="dl_task_pdf",
            ):
                if save_local:
                    save_report_file("task_completion_report.pdf", task_pdf)

        with st.container(border=True):
            st.markdown("**Monthly Analytics Report**")
            st.caption("Monthly completion counts, submission volume, average scores, and weekly velocity chart.")
            monthly_pdf = generate_monthly_analytics_pdf(monthly_df, weekly_df, kpis)
            if st.download_button(
                "Download Monthly Analytics PDF",
                data=monthly_pdf,
                file_name="monthly_analytics_report.pdf",
                mime="application/pdf",
                key="dl_monthly_pdf",
            ):
                if save_local:
                    save_report_file("monthly_analytics_report.pdf", monthly_pdf)

    st.markdown('<div class="section-title">2. Excel Workbook & CSV Dataset Exports</div>', unsafe_allow_html=True)
    ex1, ex2 = st.columns(2)
    with ex1:
        with st.container(border=True):
            st.markdown("**Multi-Sheet Excel Workbook (OpenPyXL)**")
            st.caption("Includes Executive Summary, Student Progress, Tasks, Submissions, Milestones, At-Risk, and Monthly sheets.")
            xlsx_bytes = generate_excel_workbook(
                kpis, prog_df, tasks_df, subs_df, miles_df, at_risk_df, monthly_df
            )
            if st.download_button(
                "Download Full Excel Workbook (.xlsx)",
                data=xlsx_bytes,
                file_name="internship_analytics_export.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                key="dl_xlsx",
            ):
                if save_local:
                    save_report_file("internship_analytics_export.xlsx", xlsx_bytes)

    with ex2:
        with st.container(border=True):
            st.markdown("**CSV Progress & Dataset Downloads**")
            st.caption("Export individual CSV tables or computed student progress summaries.")
            csv_choice = st.selectbox(
                "Select Dataset to Export",
                [
                    "Student Progress Summary",
                    "Students (students.csv)",
                    "Tasks (tasks.csv)",
                    "Submissions (submissions.csv)",
                    "Milestones (milestones.csv)",
                    "At-Risk Students",
                ],
                key="csv_export_choice",
            )
            csv_map = {
                "Student Progress Summary": (prog_df, "student_progress_summary.csv"),
                "Students (students.csv)": (students_df, "students_export.csv"),
                "Tasks (tasks.csv)": (tasks_df, "tasks_export.csv"),
                "Submissions (submissions.csv)": (subs_df, "submissions_export.csv"),
                "Milestones (milestones.csv)": (miles_df, "milestones_export.csv"),
                "At-Risk Students": (at_risk_df, "at_risk_students.csv"),
            }
            chosen_df, chosen_fname = csv_map[csv_choice]
            st.download_button(
                f"Download {chosen_fname}",
                data=dataframe_to_csv_bytes(chosen_df),
                file_name=chosen_fname,
                mime="text/csv",
                key="dl_csv",
            )


# ----------------------------------------------------------------------
# Application Entrypoint
# ----------------------------------------------------------------------
def main() -> None:
    inject_custom_css()
    dm = DataManager()
    datasets = dm.load_all()
    raw_students = datasets["students"]
    raw_tasks = datasets["tasks"]
    raw_submissions = datasets["submissions"]
    raw_milestones = datasets["milestones"]

    # Sidebar Branding & Navigation
    with st.sidebar:
        logo_path = DEFAULT_ASSETS_DIR / "logo.svg"
        if logo_path.exists():
            st.markdown(logo_path.read_text(encoding="utf-8"), unsafe_allow_html=True)
        else:
            st.markdown("### DATA ALCOTT SYSTEMS")

        st.markdown(
            """
            <div style="background:rgba(30,58,138,0.45);border:1px solid rgba(96,165,250,0.3);
                        border-radius:10px;padding:0.65rem 0.75rem;margin:0.65rem 0 0.9rem 0;font-size:0.78rem;">
                <div style="font-weight:700;color:#FFFFFF;">AI Internship Progress Tracker</div>
                <div style="color:#93C5FD;margin-top:0.15rem;">Task ID: AI-SS-009</div>
                <div style="color:#CBD5E1;margin-top:0.15rem;">Dharshan M. · DAS015035</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        page = st.radio(
            "Navigation",
            [
                "Overview Dashboard",
                "Student Management",
                "Task Management",
                "Progress & Milestones",
                "Analytics & At-Risk",
                "Reports & Data Export",
            ],
            key="nav_page",
        )

        st.divider()
        st.markdown("**Dashboard Controls**")
        threshold = float(
            st.slider(
                "At-Risk Threshold (%)",
                min_value=20,
                max_value=90,
                value=60,
                step=5,
                help="Students with completion rate below this percentage are flagged At Risk.",
            )
        )

        # Dashboard Date Filters
        use_date_filter = st.checkbox("Enable Date Range Filter", value=False)
        filter_start = None
        filter_end = None
        filter_label = "All Dates"
        if use_date_filter:
            all_dates = [
                d
                for d in (
                    [parse_iso_date(v) for v in raw_tasks["assigned_date"]]
                    + [parse_iso_date(v) for v in raw_submissions["submitted_date"]]
                )
                if d is not None
            ]
            min_d = min(all_dates) if all_dates else date(2026, 9, 1)
            max_d = max(all_dates) if all_dates else date.today()
            if max_d < min_d:
                max_d = min_d
            filter_start = st.date_input("From Date", value=min_d, min_value=min_d, max_value=max_d)
            filter_end = st.date_input("To Date", value=max_d, min_value=min_d, max_value=max_d)
            if filter_end < filter_start:
                st.warning("End date adjusted to match Start date.")
                filter_end = filter_start
            filter_label = f"{filter_start.isoformat()} → {filter_end.isoformat()}"

        st.divider()
        st.markdown("**Demo Data Controls**")
        st.caption(
            f"CSV Records: {len(raw_students)} students · {len(raw_tasks)} tasks · "
            f"{len(raw_submissions)} submissions · {len(raw_milestones)} milestones"
        )
        confirm_reset = st.checkbox("Confirm reset to sample data", key="confirm_demo_reset")
        if st.button("Reset Demo Data", disabled=not confirm_reset):
            dm.reset_demo_data()
            st.success("Demo CSV datasets restored.")
            st.rerun()

    # Dynamic Computation Layer
    filtered_tasks, filtered_submissions = apply_date_filter(
        raw_tasks, raw_submissions, start_date=filter_start, end_date=filter_end
    )

    # Filtered metrics (respecting dashboard date filters)
    student_progress_df = compute_student_progress(
        raw_students,
        filtered_tasks,
        filtered_submissions,
        raw_milestones,
        at_risk_threshold=threshold,
    )
    # Full unfiltered student progress (for directory/profile consistency)
    all_student_progress_df = compute_student_progress(
        raw_students,
        raw_tasks,
        raw_submissions,
        raw_milestones,
        at_risk_threshold=threshold,
    )
    kpis = compute_overall_kpis(
        student_progress_df,
        filtered_tasks,
        filtered_submissions,
        at_risk_threshold=threshold,
    )
    all_kpis = compute_overall_kpis(
        all_student_progress_df,
        raw_tasks,
        raw_submissions,
        at_risk_threshold=threshold,
    )

    ctx: Dict[str, Any] = {
        "raw_students": raw_students,
        "raw_tasks": raw_tasks,
        "raw_submissions": raw_submissions,
        "raw_milestones": raw_milestones,
        "filtered_tasks": filtered_tasks,
        "filtered_submissions": filtered_submissions,
        "student_progress_df": student_progress_df,
        "all_student_progress_df": all_student_progress_df,
        "kpis": kpis,
        "all_kpis": all_kpis,
        "status_df": get_task_status_distribution(filtered_tasks),
        "diff_df": get_difficulty_comparison(filtered_tasks),
        "weekly_df": get_weekly_progress(filtered_tasks, filtered_submissions),
        "ranking_df": get_student_ranking(student_progress_df),
        "recent_df": get_recent_activities(
            filtered_tasks, filtered_submissions, raw_milestones, raw_students, limit=15
        ),
        "monthly_df": get_monthly_analytics(filtered_tasks, filtered_submissions),
        "at_risk_df": identify_at_risk_students(
            student_progress_df, filtered_tasks, threshold=threshold
        ),
        "threshold": threshold,
        "filter_label": filter_label,
    }

    if page == "Overview Dashboard":
        render_overview_dashboard(ctx)
    elif page == "Student Management":
        render_student_management(dm, ctx)
    elif page == "Task Management":
        render_task_management(dm, ctx)
    elif page == "Progress & Milestones":
        render_progress_and_milestones(dm, ctx)
    elif page == "Analytics & At-Risk":
        render_analytics_and_at_risk(ctx)
    elif page == "Reports & Data Export":
        render_reports_and_export(dm, ctx)


if __name__ == "__main__":
    main()
