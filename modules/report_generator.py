"""Professional PDF (ReportLab), Excel (OpenPyXL), and CSV report generators."""

from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from PIL import Image as PILImage
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from modules.data_manager import DEFAULT_REPORTS_DIR
from modules.visualizations import (
    mpl_completion_donut,
    mpl_difficulty_comparison,
    mpl_student_performance_bar,
    mpl_task_status_pie,
    mpl_weekly_progress_line,
)


RL_NAVY = colors.HexColor("#0F172A")
RL_BLUE = colors.HexColor("#2563EB")
RL_LIGHT_BG = colors.HexColor("#F8FAFC")
RL_BORDER = colors.HexColor("#CBD5E1")
RL_TEXT = colors.HexColor("#1E293B")
RL_MUTED = colors.HexColor("#64748B")


def save_report_file(filename: str, content: bytes, reports_dir: Optional[Path] = None) -> Path:
    """Persist generated report bytes into the reports/ directory."""
    target_dir = reports_dir or DEFAULT_REPORTS_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / filename
    out_path.write_bytes(content)
    return out_path


def dataframe_to_csv_bytes(df: pd.DataFrame) -> bytes:
    """Serialize a DataFrame into UTF-8 CSV bytes."""
    return df.to_csv(index=False).encode("utf-8")


# ======================================================================
# ReportLab PDF Helpers
# ======================================================================
def _get_styles() -> Dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    return {
        "title": ParagraphStyle(
            "ReportTitle",
            parent=base["Heading1"],
            fontName="Helvetica-Bold",
            fontSize=16,
            leading=20,
            textColor=RL_NAVY,
            spaceAfter=4,
        ),
        "subtitle": ParagraphStyle(
            "ReportSubtitle",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9.5,
            leading=13,
            textColor=RL_MUTED,
            spaceAfter=10,
        ),
        "section": ParagraphStyle(
            "SectionHeading",
            parent=base["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=11.5,
            leading=15,
            textColor=RL_NAVY,
            spaceBefore=10,
            spaceAfter=6,
        ),
        "body": ParagraphStyle(
            "BodyText",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=9,
            leading=13,
            textColor=RL_TEXT,
            spaceAfter=6,
        ),
        "cell": ParagraphStyle(
            "TableCell",
            parent=base["Normal"],
            fontName="Helvetica",
            fontSize=8,
            leading=10.5,
            textColor=RL_TEXT,
        ),
        "cell_hdr": ParagraphStyle(
            "TableCellHeader",
            parent=base["Normal"],
            fontName="Helvetica-Bold",
            fontSize=8,
            leading=10.5,
            textColor=colors.white,
        ),
    }


def _draw_header_footer(canvas, doc) -> None:
    canvas.saveState()
    page_w, page_h = A4

    # Top Navy Banner
    canvas.setFillColor(RL_NAVY)
    canvas.rect(0, page_h - 48, page_w, 48, fill=1, stroke=0)
    canvas.setFillColor(RL_BLUE)
    canvas.rect(0, page_h - 51, page_w, 3, fill=1, stroke=0)

    canvas.setFillColor(colors.white)
    canvas.setFont("Helvetica-Bold", 11)
    canvas.drawString(36, page_h - 24, "AI INTERNSHIP PROGRESS TRACKER")
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#93C5FD"))
    canvas.drawString(
        36,
        page_h - 38,
        "Data Alcott Systems  |  Task ID: AI-SS-009  |  Lead Intern: Dharshan M. (DAS015035)",
    )

    # Bottom Footer
    canvas.setStrokeColor(RL_BORDER)
    canvas.setLineWidth(0.6)
    canvas.line(36, 36, page_w - 36, 36)
    canvas.setFillColor(RL_MUTED)
    canvas.setFont("Helvetica", 7.5)
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    canvas.drawString(36, 23, f"Generated on {ts}  |  Data Alcott Systems Analytics Suite")
    canvas.drawRightString(page_w - 36, 23, f"Page {doc.page}")
    canvas.restoreState()


def _build_pdf_doc(buffer: io.BytesIO) -> SimpleDocTemplate:
    return SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=36,
        rightMargin=36,
        topMargin=66,
        bottomMargin=48,
    )


def _styled_table(
    headers: List[str],
    rows: List[List[Any]],
    col_widths: Optional[List[float]] = None,
    styles_map: Optional[Dict[str, ParagraphStyle]] = None,
) -> Table:
    st_map = styles_map or _get_styles()
    table_data = [[Paragraph(str(h), st_map["cell_hdr"]) for h in headers]]
    for row in rows:
        table_data.append([Paragraph(str(v), st_map["cell"]) for v in row])

    tbl = Table(table_data, colWidths=col_widths, repeatRows=1)
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), RL_NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, RL_LIGHT_BG]),
                ("GRID", (0, 0), (-1, -1), 0.45, RL_BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return tbl


def _png_to_rl_image(png_bytes: bytes, max_width: float = 480.0) -> RLImage:
    pil_img = PILImage.open(io.BytesIO(png_bytes))
    w, h = pil_img.size
    ratio = h / float(w) if w else 0.6
    target_w = min(max_width, 500.0)
    target_h = target_w * ratio
    return RLImage(io.BytesIO(png_bytes), width=target_w, height=target_h)


def _kpi_strip(items: List[tuple[str, str]], styles_map: Dict[str, ParagraphStyle]) -> Table:
    headers = [label for label, _ in items]
    values = [val for _, val in items]
    tbl = Table(
        [
            [Paragraph(h, styles_map["cell_hdr"]) for h in headers],
            [Paragraph(f"<b>{v}</b>", styles_map["body"]) for v in values],
        ],
        colWidths=[520.0 / len(items)] * len(items),
    )
    tbl.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), RL_BLUE),
                ("BACKGROUND", (0, 1), (-1, 1), RL_LIGHT_BG),
                ("GRID", (0, 0), (-1, -1), 0.5, RL_BORDER),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return tbl


# ======================================================================
# 5 Required PDF Report Generators
# ======================================================================
def generate_individual_student_pdf(
    student_row: pd.Series,
    student_tasks_df: pd.DataFrame,
    student_milestones_df: pd.DataFrame,
) -> bytes:
    """1. Individual Student Progress Report PDF."""
    buf = io.BytesIO()
    doc = _build_pdf_doc(buf)
    st_map = _get_styles()
    story: List[Any] = []

    sid = student_row["student_id"]
    sname = student_row["student_name"]
    story.append(Paragraph(f"Individual Student Progress Report — {sname}", st_map["title"]))
    story.append(
        Paragraph(
            f"Student ID: {sid}  |  Track: {student_row['track']}  |  Mentor: {student_row['mentor']}  |  "
            f"Term: {student_row['start_date']} to {student_row['end_date']}",
            st_map["subtitle"],
        )
    )

    story.append(
        _kpi_strip(
            [
                ("Assigned Tasks", str(student_row["total_tasks"])),
                ("Completed", str(student_row["completed_tasks"])),
                ("Completion Rate", f"{student_row['completion_rate']:.1f}%"),
                ("Avg Score", f"{student_row['avg_score']:.1f}%"),
                ("Status", str(student_row["current_status"])),
            ],
            st_map,
        )
    )
    story.append(Spacer(1, 12))

    # Donut Chart
    donut_png = mpl_completion_donut(
        float(student_row["completion_rate"]),
        int(student_row["completed_tasks"]),
        int(student_row["pending_tasks"]),
        title=f"{sname} ({sid}) — Completion Overview",
    )
    story.append(_png_to_rl_image(donut_png, max_width=320.0))
    story.append(Spacer(1, 10))

    # Assigned Tasks Table
    story.append(Paragraph("Assigned Tasks & Deadlines", st_map["section"]))
    if student_tasks_df.empty:
        story.append(Paragraph("No tasks currently assigned to this student.", st_map["body"]))
    else:
        t_rows = [
            [
                r["task_id"],
                r["title"],
                r["difficulty"],
                r["status"],
                r["deadline"],
                r["completed_date"] or "—",
            ]
            for _, r in student_tasks_df.iterrows()
        ]
        story.append(
            _styled_table(
                ["Task ID", "Title", "Difficulty", "Status", "Deadline", "Completed"],
                t_rows,
                col_widths=[60, 195, 68, 72, 62, 63],
                styles_map=st_map,
            )
        )

    story.append(Spacer(1, 12))
    story.append(Paragraph("Internship Milestone Tracker", st_map["section"]))
    if student_milestones_df.empty:
        story.append(Paragraph("No milestones recorded.", st_map["body"]))
    else:
        m_rows = [
            [
                r["milestone_name"],
                r["status"],
                r["target_date"],
                r["achieved_date"] or "—",
                r["notes"],
            ]
            for _, r in student_milestones_df.iterrows()
        ]
        story.append(
            _styled_table(
                ["Milestone", "Status", "Target Date", "Achieved", "Notes"],
                m_rows,
                col_widths=[125, 65, 68, 68, 194],
                styles_map=st_map,
            )
        )

    doc.build(story, onFirstPage=_draw_header_footer, onLaterPages=_draw_header_footer)
    return buf.getvalue()


def generate_overall_performance_pdf(
    kpis: Dict[str, Any],
    ranking_df: pd.DataFrame,
    status_df: pd.DataFrame,
    diff_df: pd.DataFrame,
) -> bytes:
    """2. Overall Internship Performance Report PDF."""
    buf = io.BytesIO()
    doc = _build_pdf_doc(buf)
    st_map = _get_styles()
    story: List[Any] = []

    story.append(Paragraph("Overall Internship Performance Report", st_map["title"]))
    story.append(
        Paragraph(
            "Cohort-wide KPI summary, student performance leaderboard, and task analytics.",
            st_map["subtitle"],
        )
    )

    story.append(
        _kpi_strip(
            [
                ("Total Students", str(kpis["total_students"])),
                ("Total Tasks", str(kpis["total_tasks"])),
                ("Completed Tasks", str(kpis["completed_tasks"])),
                ("Avg Completion", f"{kpis['avg_completion_rate']:.1f}%"),
                ("Avg Score", f"{kpis['avg_performance_score']:.1f}%"),
                ("At-Risk", str(kpis["students_at_risk"])),
            ],
            st_map,
        )
    )
    story.append(Spacer(1, 12))

    perf_png = mpl_student_performance_bar(ranking_df)
    story.append(Paragraph("Student Performance Comparison", st_map["section"]))
    story.append(_png_to_rl_image(perf_png, max_width=470.0))
    story.append(Spacer(1, 10))

    pie_png = mpl_task_status_pie(status_df)
    story.append(Paragraph("Task Status Distribution", st_map["section"]))
    story.append(_png_to_rl_image(pie_png, max_width=340.0))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Student Performance Ranking", st_map["section"]))
    if not ranking_df.empty:
        r_rows = [
            [
                f"#{int(r['rank'])}",
                r["student_id"],
                r["student_name"],
                r["track"],
                f"{int(r['completed_tasks'])}/{int(r['total_tasks'])}",
                f"{r['completion_rate']:.1f}%",
                f"{r['avg_score']:.1f}%",
                r["current_status"],
            ]
            for _, r in ranking_df.iterrows()
        ]
        story.append(
            _styled_table(
                ["Rank", "ID", "Student", "Track", "Tasks", "Completion", "Score", "Status"],
                r_rows,
                col_widths=[34, 62, 95, 90, 44, 58, 48, 89],
                styles_map=st_map,
            )
        )

    story.append(Spacer(1, 10))
    story.append(Paragraph("Completion by Difficulty Level", st_map["section"]))
    d_rows = [
        [
            r["difficulty"],
            r["total"],
            r["completed"],
            r["in_progress"],
            r["under_review"],
            r["not_started"],
            f"{r['completion_rate']:.1f}%",
        ]
        for _, r in diff_df.iterrows()
    ]
    story.append(
        _styled_table(
            ["Difficulty", "Total", "Completed", "In Progress", "Under Review", "Not Started", "Rate"],
            d_rows,
            col_widths=[90, 55, 70, 75, 80, 75, 75],
            styles_map=st_map,
        )
    )

    doc.build(story, onFirstPage=_draw_header_footer, onLaterPages=_draw_header_footer)
    return buf.getvalue()


def generate_task_completion_pdf(
    tasks_df: pd.DataFrame,
    students_df: pd.DataFrame,
    status_df: pd.DataFrame,
    diff_df: pd.DataFrame,
) -> bytes:
    """3. Task Completion Report PDF."""
    buf = io.BytesIO()
    doc = _build_pdf_doc(buf)
    st_map = _get_styles()
    story: List[Any] = []

    total = len(tasks_df)
    comp = int((tasks_df["status"] == "Completed").sum()) if total else 0
    in_prog = int((tasks_df["status"] == "In Progress").sum()) if total else 0
    pend = total - comp
    rate = (comp / total * 100.0) if total else 0.0

    story.append(Paragraph("Task Completion Report", st_map["title"]))
    story.append(
        Paragraph(
            "Detailed breakdown of task execution across statuses, difficulty tiers, and deadlines.",
            st_map["subtitle"],
        )
    )
    story.append(
        _kpi_strip(
            [
                ("Total Tasks", str(total)),
                ("Completed", str(comp)),
                ("In Progress", str(in_prog)),
                ("Pending / Other", str(pend)),
                ("Completion Rate", f"{rate:.1f}%"),
            ],
            st_map,
        )
    )
    story.append(Spacer(1, 12))

    diff_png = mpl_difficulty_comparison(diff_df)
    story.append(_png_to_rl_image(diff_png, max_width=420.0))
    story.append(Spacer(1, 10))

    name_map = dict(zip(students_df["student_id"], students_df["student_name"])) if not students_df.empty else {}
    story.append(Paragraph("Complete Task Register", st_map["section"]))
    if tasks_df.empty:
        story.append(Paragraph("No tasks match the current dataset.", st_map["body"]))
    else:
        rows = [
            [
                r["task_id"],
                r["title"],
                f"{name_map.get(r['student_id'], r['student_id'])} ({r['student_id']})",
                r["difficulty"],
                r["status"],
                r["deadline"],
            ]
            for _, r in tasks_df.iterrows()
        ]
        story.append(
            _styled_table(
                ["Task ID", "Task Title", "Assigned Student", "Difficulty", "Status", "Deadline"],
                rows,
                col_widths=[55, 165, 120, 62, 63, 55],
                styles_map=st_map,
            )
        )

    doc.build(story, onFirstPage=_draw_header_footer, onLaterPages=_draw_header_footer)
    return buf.getvalue()


def generate_at_risk_pdf(
    at_risk_df: pd.DataFrame,
    threshold: float,
    total_students: int,
) -> bytes:
    """4. At-Risk Student Report PDF."""
    buf = io.BytesIO()
    doc = _build_pdf_doc(buf)
    st_map = _get_styles()
    story: List[Any] = []

    story.append(Paragraph("At-Risk Student Identification Report", st_map["title"]))
    story.append(
        Paragraph(
            f"Students whose task completion rate is below the configured {threshold:.0f}% threshold.",
            st_map["subtitle"],
        )
    )

    story.append(
        _kpi_strip(
            [
                ("Configured Threshold", f"{threshold:.0f}%"),
                ("Total Cohort Size", str(total_students)),
                ("Students At Risk", str(len(at_risk_df))),
                (
                    "High Severity",
                    str(int((at_risk_df["risk_severity"] == "High").sum())) if not at_risk_df.empty else "0",
                ),
            ],
            st_map,
        )
    )
    story.append(Spacer(1, 14))

    story.append(Paragraph("At-Risk Roster & Improvement Recommendations", st_map["section"]))
    if at_risk_df.empty:
        story.append(
            Paragraph(
                f"No students are currently below the {threshold:.0f}% completion threshold.",
                st_map["body"],
            )
        )
    else:
        rows = [
            [
                r["student_id"],
                r["student_name"],
                f"{r['completion_rate']:.1f}%",
                f"{int(r['pending_tasks'])} ({int(r['overdue_tasks'])} overdue)",
                r["risk_severity"],
                r["recommendations"],
            ]
            for _, r in at_risk_df.iterrows()
        ]
        story.append(
            _styled_table(
                ["ID", "Student Name", "Completion", "Pending", "Severity", "Recommended Actions"],
                rows,
                col_widths=[60, 82, 54, 65, 48, 211],
                styles_map=st_map,
            )
        )

    doc.build(story, onFirstPage=_draw_header_footer, onLaterPages=_draw_header_footer)
    return buf.getvalue()


def generate_monthly_analytics_pdf(
    monthly_df: pd.DataFrame,
    weekly_df: pd.DataFrame,
    kpis: Dict[str, Any],
) -> bytes:
    """5. Monthly Analytics Report PDF."""
    buf = io.BytesIO()
    doc = _build_pdf_doc(buf)
    st_map = _get_styles()
    story: List[Any] = []

    story.append(Paragraph("Monthly Internship Analytics Report", st_map["title"]))
    story.append(
        Paragraph(
            "Month-over-month task velocity, submission volume, and evaluation score trends.",
            st_map["subtitle"],
        )
    )

    story.append(
        _kpi_strip(
            [
                ("Active Months", str(len(monthly_df))),
                ("Total Completed", str(kpis["completed_tasks"])),
                ("Overall Rate", f"{kpis['overall_completion_rate']:.1f}%"),
                ("Cohort Avg Score", f"{kpis['avg_performance_score']:.1f}%"),
            ],
            st_map,
        )
    )
    story.append(Spacer(1, 12))

    weekly_png = mpl_weekly_progress_line(weekly_df, title="Weekly Completion & Cumulative Trend")
    story.append(Paragraph("Weekly Velocity & Cumulative Progress", st_map["section"]))
    story.append(_png_to_rl_image(weekly_png, max_width=470.0))
    story.append(Spacer(1, 10))

    story.append(Paragraph("Monthly Summary Breakdown", st_map["section"]))
    if monthly_df.empty:
        story.append(Paragraph("No monthly records available.", st_map["body"]))
    else:
        m_rows = [
            [
                r["month"],
                r["tasks_assigned"],
                r["tasks_completed"],
                r["submissions_logged"],
                f"{r['avg_score']:.1f}%",
            ]
            for _, r in monthly_df.iterrows()
        ]
        story.append(
            _styled_table(
                ["Month", "Tasks Assigned", "Tasks Completed", "Submissions Logged", "Avg Score"],
                m_rows,
                col_widths=[95, 105, 105, 115, 100],
                styles_map=st_map,
            )
        )

    doc.build(story, onFirstPage=_draw_header_footer, onLaterPages=_draw_header_footer)
    return buf.getvalue()


# ======================================================================
# OpenPyXL Multi-Sheet Excel Export
# ======================================================================
def _write_df_sheet(wb: Workbook, title: str, df: pd.DataFrame) -> None:
    ws = wb.create_sheet(title=title[:31])
    header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    stripe_fill = PatternFill(start_color="F8FAFC", end_color="F8FAFC", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="FFFFFF")
    body_font = Font(name="Calibri", size=10, color="0F172A")
    thin_side = Side(style="thin", color="CBD5E1")
    border = Border(left=thin_side, right=thin_side, top=thin_side, bottom=thin_side)

    if df.empty:
        ws.append(["No records available"])
        return

    headers = list(df.columns)
    ws.append(headers)
    for col_idx in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_idx)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="left", vertical="center")
        cell.border = border

    for row_idx, row in enumerate(df.itertuples(index=False, name=None), start=2):
        cleaned = [("" if pd.isna(v) else v) for v in row]
        ws.append(cleaned)
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.font = body_font
            cell.border = border
            cell.alignment = Alignment(vertical="center", wrap_text=False)
            if row_idx % 2 == 1:
                cell.fill = stripe_fill

    ws.freeze_panes = "A2"
    for col_idx, col_name in enumerate(headers, start=1):
        max_len = max(
            [len(str(col_name))]
            + [len(str(v)) for v in df[col_name].fillna("").tolist()]
        )
        ws.column_dimensions[get_column_letter(col_idx)].width = min(max_len + 4, 42)


def generate_excel_workbook(
    kpis: Dict[str, Any],
    student_progress_df: pd.DataFrame,
    tasks_df: pd.DataFrame,
    submissions_df: pd.DataFrame,
    milestones_df: pd.DataFrame,
    at_risk_df: pd.DataFrame,
    monthly_df: pd.DataFrame,
) -> bytes:
    """Create a professionally formatted multi-sheet Excel workbook."""
    wb = Workbook()
    default_ws = wb.active
    wb.remove(default_ws)

    summary_rows = [
        {"Metric": "Project Title", "Value": "AI Internship Progress Tracker"},
        {"Metric": "Internship Task ID", "Value": "AI-SS-009"},
        {"Metric": "Company", "Value": "Data Alcott Systems"},
        {"Metric": "Lead Student", "Value": "Dharshan M. (DAS015035)"},
        {"Metric": "Generated At", "Value": datetime.now().strftime("%Y-%m-%d %H:%M:%S")},
        {"Metric": "Total Students", "Value": kpis["total_students"]},
        {"Metric": "Total Tasks", "Value": kpis["total_tasks"]},
        {"Metric": "Completed Tasks", "Value": kpis["completed_tasks"]},
        {"Metric": "Tasks In Progress", "Value": kpis["in_progress_tasks"]},
        {"Metric": "Pending Tasks", "Value": kpis["pending_tasks"]},
        {"Metric": "Average Completion Rate (%)", "Value": kpis["avg_completion_rate"]},
        {"Metric": "Average Performance Score (%)", "Value": kpis["avg_performance_score"]},
        {"Metric": "Students At Risk", "Value": kpis["students_at_risk"]},
    ]
    _write_df_sheet(wb, "Executive Summary", pd.DataFrame(summary_rows))
    _write_df_sheet(wb, "Student Progress", student_progress_df)
    _write_df_sheet(wb, "Tasks", tasks_df)
    _write_df_sheet(wb, "Submissions", submissions_df)
    _write_df_sheet(wb, "Milestones", milestones_df)
    _write_df_sheet(wb, "At-Risk Students", at_risk_df)
    _write_df_sheet(wb, "Monthly Analytics", monthly_df)

    buf = io.BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf.getvalue()
