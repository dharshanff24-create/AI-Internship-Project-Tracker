"""Interactive Plotly charts and downloadable Matplotlib visualizations."""

from __future__ import annotations

import io
from typing import Dict

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go


NAVY = "#0F172A"
DEEP_NAVY = "#1E3A8A"
BLUE = "#2563EB"
LIGHT_BLUE = "#60A5FA"
SLATE = "#64748B"
GRID_COLOR = "#E2E8F0"

STATUS_COLOR_MAP: Dict[str, str] = {
    "Completed": "#10B981",
    "In Progress": "#2563EB",
    "Under Review": "#F59E0B",
    "Not Started": "#94A3B8",
}

DIFFICULTY_COLORS: Dict[str, str] = {
    "Beginner": "#60A5FA",
    "Intermediate": "#2563EB",
    "Advanced": "#1E3A8A",
}


def _apply_plotly_theme(fig: go.Figure, height: int = 360) -> go.Figure:
    fig.update_layout(
        height=height,
        margin=dict(l=20, r=20, t=74, b=36),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, Segoe UI, Arial, sans-serif", color=NAVY, size=12),
        title=dict(font=dict(size=15, color=NAVY), x=0.0, xanchor="left", y=0.97, yanchor="top"),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0.0,
            font=dict(size=11),
        ),
        hoverlabel=dict(bgcolor=NAVY, font_color="#FFFFFF", font_size=12),
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID_COLOR, tickfont=dict(color=SLATE))
    fig.update_yaxes(gridcolor=GRID_COLOR, zeroline=False, tickfont=dict(color=SLATE))
    return fig


def _fig_to_png_bytes(fig: plt.Figure) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=180, bbox_inches="tight", facecolor="#FFFFFF")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


# ======================================================================
# Interactive Plotly Visualizations
# ======================================================================
def plotly_completion_donut(
    completion_rate: float,
    completed: int,
    pending: int,
    title: str = "Overall Internship Completion",
) -> go.Figure:
    """Donut chart showing overall completion percentage vs remaining tasks."""
    values = [max(completed, 0), max(pending, 0)]
    if sum(values) == 0:
        values = [0, 1]
    fig = go.Figure(
        data=[
            go.Pie(
                labels=["Completed", "Remaining"],
                values=values,
                hole=0.68,
                marker=dict(colors=[BLUE, "#E2E8F0"], line=dict(color="#FFFFFF", width=2)),
                textinfo="none",
                hovertemplate="%{label}: %{value} tasks (%{percent})<extra></extra>",
            )
        ]
    )
    fig.add_annotation(
        text=f"<b>{completion_rate:.1f}%</b><br><span style='font-size:11px;color:#64748B'>Completed</span>",
        x=0.5,
        y=0.5,
        showarrow=False,
        font=dict(size=22, color=NAVY),
    )
    fig.update_layout(title=title)
    return _apply_plotly_theme(fig, height=340)


def plotly_task_status_pie(
    status_df: pd.DataFrame,
    title: str = "Task Status Distribution",
) -> go.Figure:
    """Pie chart showing task counts across the 4 workflow statuses."""
    if status_df.empty or status_df["count"].sum() == 0:
        fig = go.Figure()
        fig.add_annotation(text="No task data available", showarrow=False)
        fig.update_layout(title=title)
        return _apply_plotly_theme(fig, height=340)

    colors = [STATUS_COLOR_MAP.get(s, BLUE) for s in status_df["status"]]
    fig = go.Figure(
        data=[
            go.Pie(
                labels=status_df["status"],
                values=status_df["count"],
                marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2)),
                textposition="inside",
                textinfo="percent+value",
                hovertemplate="<b>%{label}</b><br>Tasks: %{value}<br>Share: %{percent}<extra></extra>",
            )
        ]
    )
    fig.update_layout(title=title)
    return _apply_plotly_theme(fig, height=340)


def plotly_student_performance_bar(
    ranking_df: pd.DataFrame,
    title: str = "Student Performance Comparison",
) -> go.Figure:
    """Grouped horizontal bar chart comparing completion rate and average score."""
    if ranking_df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No student performance data available", showarrow=False)
        fig.update_layout(title=title)
        return _apply_plotly_theme(fig, height=380)

    df = ranking_df.sort_values(by="performance_index", ascending=True)
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            y=df["student_name"],
            x=df["completion_rate"],
            name="Completion Rate (%)",
            orientation="h",
            marker_color=BLUE,
            hovertemplate="<b>%{y}</b><br>Completion: %{x:.1f}%<extra></extra>",
        )
    )
    fig.add_trace(
        go.Bar(
            y=df["student_name"],
            x=df["avg_score"],
            name="Avg Evaluation Score (%)",
            orientation="h",
            marker_color=LIGHT_BLUE,
            hovertemplate="<b>%{y}</b><br>Avg Score: %{x:.1f}%<extra></extra>",
        )
    )
    fig.update_layout(
        title=title,
        barmode="group",
        xaxis=dict(title="Percentage (%)", range=[0, 108]),
        yaxis=dict(title=""),
    )
    return _apply_plotly_theme(fig, height=max(360, 36 * len(df) + 90))


def plotly_weekly_progress_line(
    weekly_df: pd.DataFrame,
    title: str = "Weekly Progress Analysis",
) -> go.Figure:
    """Dual-trace chart for weekly completions and cumulative cohort completion %."""
    if weekly_df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No weekly completion activity in selected range", showarrow=False)
        fig.update_layout(title=title)
        return _apply_plotly_theme(fig, height=360)

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=weekly_df["week_label"],
            y=weekly_df["tasks_completed"],
            name="Tasks Completed (Weekly)",
            marker_color="#BFDBFE",
            yaxis="y",
            hovertemplate="Week of %{x}<br>Completed: %{y} tasks<extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            x=weekly_df["week_label"],
            y=weekly_df["cumulative_completion_pct"],
            name="Cumulative Completion (%)",
            mode="lines+markers",
            line=dict(color=DEEP_NAVY, width=3),
            marker=dict(size=7, color=BLUE, line=dict(color="#FFFFFF", width=1.5)),
            yaxis="y2",
            hovertemplate="Week of %{x}<br>Cumulative: %{y:.1f}%<extra></extra>",
        )
    )
    fig.update_layout(
        title=title,
        yaxis=dict(title="Tasks Completed", rangemode="tozero"),
        yaxis2=dict(
            title="Cumulative %",
            overlaying="y",
            side="right",
            range=[0, 105],
            showgrid=False,
        ),
    )
    return _apply_plotly_theme(fig, height=360)


def plotly_difficulty_comparison(
    diff_df: pd.DataFrame,
    title: str = "Task Completion by Difficulty",
) -> go.Figure:
    """Stacked bar comparison of task statuses across Beginner/Intermediate/Advanced."""
    if diff_df.empty or diff_df["total"].sum() == 0:
        fig = go.Figure()
        fig.add_annotation(text="No task difficulty data available", showarrow=False)
        fig.update_layout(title=title)
        return _apply_plotly_theme(fig, height=350)

    fig = go.Figure()
    series_map = [
        ("completed", "Completed", STATUS_COLOR_MAP["Completed"]),
        ("in_progress", "In Progress", STATUS_COLOR_MAP["In Progress"]),
        ("under_review", "Under Review", STATUS_COLOR_MAP["Under Review"]),
        ("not_started", "Not Started", STATUS_COLOR_MAP["Not Started"]),
    ]
    for col, label, color in series_map:
        fig.add_trace(
            go.Bar(
                x=diff_df["difficulty"],
                y=diff_df[col],
                name=label,
                marker_color=color,
                hovertemplate=f"<b>%{{x}}</b><br>{label}: %{{y}}<extra></extra>",
            )
        )
    fig.update_layout(
        title=title,
        barmode="stack",
        yaxis=dict(title="Number of Tasks"),
        xaxis=dict(title="Difficulty Level"),
    )
    return _apply_plotly_theme(fig, height=350)


def plotly_student_profile_chart(
    student_tasks_df: pd.DataFrame,
    student_name: str,
) -> go.Figure:
    """Visual summary of a single student's task statuses by difficulty."""
    if student_tasks_df.empty:
        fig = go.Figure()
        fig.add_annotation(text="No tasks assigned yet", showarrow=False)
        fig.update_layout(title=f"{student_name} — Task Breakdown")
        return _apply_plotly_theme(fig, height=300)

    grouped = (
        student_tasks_df.groupby(["difficulty", "status"])
        .size()
        .reset_index(name="count")
    )
    fig = px.bar(
        grouped,
        x="difficulty",
        y="count",
        color="status",
        barmode="stack",
        color_discrete_map=STATUS_COLOR_MAP,
        category_orders={"difficulty": ["Beginner", "Intermediate", "Advanced"]},
        title=f"{student_name} — Tasks by Difficulty & Status",
    )
    fig.update_layout(yaxis_title="Tasks", xaxis_title="Difficulty")
    return _apply_plotly_theme(fig, height=310)


# ======================================================================
# Downloadable Matplotlib Visualizations (High-DPI PNG Bytes)
# ======================================================================
def mpl_completion_donut(
    completion_rate: float,
    completed: int,
    pending: int,
    title: str = "Overall Internship Completion",
) -> bytes:
    """Render a crisp Matplotlib donut chart as PNG bytes."""
    fig, ax = plt.subplots(figsize=(5.5, 4.0))
    vals = [max(completed, 0), max(pending, 0)]
    if sum(vals) == 0:
        vals = [0, 1]
    ax.pie(
        vals,
        labels=["Completed", "Remaining"],
        colors=[BLUE, "#E2E8F0"],
        startangle=90,
        wedgeprops=dict(width=0.36, edgecolor="#FFFFFF", linewidth=2),
        textprops=dict(color=NAVY, fontsize=9),
    )
    ax.text(
        0,
        0.04,
        f"{completion_rate:.1f}%",
        ha="center",
        va="center",
        fontsize=18,
        fontweight="bold",
        color=NAVY,
    )
    ax.text(
        0,
        -0.18,
        "Completed",
        ha="center",
        va="center",
        fontsize=9,
        color=SLATE,
    )
    ax.set_title(title, fontsize=12, fontweight="bold", color=NAVY, pad=12)
    return _fig_to_png_bytes(fig)


def mpl_task_status_pie(
    status_df: pd.DataFrame,
    title: str = "Task Status Distribution",
) -> bytes:
    """Render task status pie chart as PNG bytes."""
    fig, ax = plt.subplots(figsize=(5.8, 4.2))
    non_zero = status_df[status_df["count"] > 0]
    if non_zero.empty:
        ax.text(0.5, 0.5, "No task data available", ha="center", va="center", color=SLATE)
        ax.axis("off")
    else:
        colors = [STATUS_COLOR_MAP.get(s, BLUE) for s in non_zero["status"]]
        ax.pie(
            non_zero["count"],
            labels=non_zero["status"],
            autopct="%1.1f%%",
            startangle=140,
            colors=colors,
            wedgeprops=dict(edgecolor="#FFFFFF", linewidth=2),
            textprops=dict(color=NAVY, fontsize=9),
        )
    ax.set_title(title, fontsize=12, fontweight="bold", color=NAVY, pad=12)
    return _fig_to_png_bytes(fig)


def mpl_student_performance_bar(
    ranking_df: pd.DataFrame,
    title: str = "Student Performance Comparison",
) -> bytes:
    """Render horizontal grouped bar chart of student completion & score."""
    fig, ax = plt.subplots(figsize=(7.5, max(4.2, 0.45 * max(len(ranking_df), 3))))
    if ranking_df.empty:
        ax.text(0.5, 0.5, "No student data available", ha="center", va="center", color=SLATE)
        ax.axis("off")
    else:
        df = ranking_df.sort_values(by="performance_index", ascending=True)
        y = np.arange(len(df))
        h = 0.36
        ax.barh(y + h / 2, df["completion_rate"], height=h, color=BLUE, label="Completion %")
        ax.barh(y - h / 2, df["avg_score"], height=h, color=LIGHT_BLUE, label="Avg Score %")
        ax.set_yticks(y)
        ax.set_yticklabels(df["student_name"], fontsize=9, color=NAVY)
        ax.set_xlim(0, 108)
        ax.set_xlabel("Percentage (%)", fontsize=9, color=SLATE)
        ax.grid(axis="x", color=GRID_COLOR, linestyle="--", linewidth=0.7)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(frameon=False, fontsize=9, loc="lower right")
    ax.set_title(title, fontsize=12, fontweight="bold", color=NAVY, pad=12)
    return _fig_to_png_bytes(fig)


def mpl_weekly_progress_line(
    weekly_df: pd.DataFrame,
    title: str = "Weekly Progress Trend",
) -> bytes:
    """Render weekly completions and cumulative trend line as PNG bytes."""
    fig, ax1 = plt.subplots(figsize=(7.5, 4.0))
    if weekly_df.empty:
        ax1.text(0.5, 0.5, "No weekly activity available", ha="center", va="center", color=SLATE)
        ax1.axis("off")
    else:
        x = np.arange(len(weekly_df))
        ax1.bar(x, weekly_df["tasks_completed"], color="#BFDBFE", label="Weekly Completions")
        ax1.set_ylabel("Tasks Completed", color=SLATE, fontsize=9)
        ax1.set_xticks(x)
        ax1.set_xticklabels(weekly_df["week_label"], rotation=30, ha="right", fontsize=8, color=NAVY)
        ax1.spines["top"].set_visible(False)

        ax2 = ax1.twinx()
        ax2.plot(
            x,
            weekly_df["cumulative_completion_pct"],
            color=DEEP_NAVY,
            marker="o",
            linewidth=2.2,
            label="Cumulative %",
        )
        ax2.set_ylabel("Cumulative Completion (%)", color=DEEP_NAVY, fontsize=9)
        ax2.set_ylim(0, 108)
        ax2.spines["top"].set_visible(False)
        ax1.grid(axis="y", color=GRID_COLOR, linestyle="--", linewidth=0.7)
    ax1.set_title(title, fontsize=12, fontweight="bold", color=NAVY, pad=12)
    return _fig_to_png_bytes(fig)


def mpl_difficulty_comparison(
    diff_df: pd.DataFrame,
    title: str = "Task Completion by Difficulty",
) -> bytes:
    """Render stacked bar chart of task statuses by difficulty as PNG bytes."""
    fig, ax = plt.subplots(figsize=(6.2, 4.0))
    if diff_df.empty or diff_df["total"].sum() == 0:
        ax.text(0.5, 0.5, "No difficulty data available", ha="center", va="center", color=SLATE)
        ax.axis("off")
    else:
        x = np.arange(len(diff_df))
        bottom = np.zeros(len(diff_df))
        for col, label, color in [
            ("completed", "Completed", STATUS_COLOR_MAP["Completed"]),
            ("in_progress", "In Progress", STATUS_COLOR_MAP["In Progress"]),
            ("under_review", "Under Review", STATUS_COLOR_MAP["Under Review"]),
            ("not_started", "Not Started", STATUS_COLOR_MAP["Not Started"]),
        ]:
            vals = diff_df[col].to_numpy(dtype=float)
            ax.bar(x, vals, bottom=bottom, color=color, label=label, width=0.52)
            bottom += vals
        ax.set_xticks(x)
        ax.set_xticklabels(diff_df["difficulty"], fontsize=9, color=NAVY)
        ax.set_ylabel("Number of Tasks", fontsize=9, color=SLATE)
        ax.grid(axis="y", color=GRID_COLOR, linestyle="--", linewidth=0.7)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.legend(frameon=False, fontsize=8, loc="upper right")
    ax.set_title(title, fontsize=12, fontweight="bold", color=NAVY, pad=12)
    return _fig_to_png_bytes(fig)
