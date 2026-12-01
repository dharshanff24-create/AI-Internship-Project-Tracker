"""Data management module for AI Internship Progress Tracker.

Handles CSV persistence, schema validation, referential integrity across
students, tasks, submissions, and milestones, and realistic demo data generation.
"""

from __future__ import annotations

import os
import re
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DATA_DIR = BASE_DIR / "data"
DEFAULT_REPORTS_DIR = BASE_DIR / "reports"
DEFAULT_ASSETS_DIR = BASE_DIR / "assets"
DEFAULT_SCREENSHOTS_DIR = BASE_DIR / "screenshots"

TASK_STATUSES = ["Not Started", "In Progress", "Under Review", "Completed"]
TASK_DIFFICULTIES = ["Beginner", "Intermediate", "Advanced"]
MILESTONE_NAMES = [
    "Internship Registration",
    "First Task Completion",
    "First Project Submission",
    "Mid-Internship Evaluation",
    "Final Project Submission",
    "Internship Completion",
]
MILESTONE_STATUSES = ["Pending", "In Progress", "Achieved"]
REVIEW_STATUSES = ["Approved", "Under Review", "Needs Revision"]
STUDENT_TRACKS = [
    "Applied AI & ML",
    "Data Science",
    "NLP Engineering",
    "Computer Vision",
    "MLOps & Analytics",
]

STUDENTS_COLUMNS = [
    "student_id",
    "student_name",
    "email",
    "track",
    "mentor",
    "start_date",
    "end_date",
    "status",
]

TASKS_COLUMNS = [
    "task_id",
    "title",
    "description",
    "student_id",
    "difficulty",
    "status",
    "assigned_date",
    "deadline",
    "completed_date",
    "max_score",
]

SUBMISSIONS_COLUMNS = [
    "submission_id",
    "task_id",
    "student_id",
    "submitted_date",
    "score",
    "review_status",
    "remarks",
    "activity_note",
]

MILESTONES_COLUMNS = [
    "milestone_id",
    "student_id",
    "milestone_name",
    "status",
    "target_date",
    "achieved_date",
    "notes",
]

EMAIL_REGEX = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")


class ValidationError(ValueError):
    """Raised when input or relational data validation fails."""


def parse_iso_date(value: Any) -> Optional[date]:
    """Parse a date-like string into a datetime.date object, or return None."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return None
    text = str(value).strip()
    if not text or text.lower() in {"nan", "nat", "none", "null"}:
        return None
    try:
        return datetime.strptime(text[:10], "%Y-%m-%d").date()
    except ValueError:
        return None


def format_iso_date(value: Any) -> str:
    """Normalize a date or date string into YYYY-MM-DD, or empty string."""
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    parsed = parse_iso_date(value)
    return parsed.isoformat() if parsed else ""


def validate_email(email: str) -> bool:
    """Return True if email matches a valid standard format."""
    return bool(EMAIL_REGEX.match((email or "").strip()))


class DataManager:
    """Manages CSV persistence, CRUD operations, and integrity checks."""

    def __init__(self, data_dir: Optional[Path | str] = None) -> None:
        self.data_dir = Path(data_dir) if data_dir else DEFAULT_DATA_DIR
        self.data_dir.mkdir(parents=True, exist_ok=True)
        DEFAULT_REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        DEFAULT_SCREENSHOTS_DIR.mkdir(parents=True, exist_ok=True)

        self.students_path = self.data_dir / "students.csv"
        self.tasks_path = self.data_dir / "tasks.csv"
        self.submissions_path = self.data_dir / "submissions.csv"
        self.milestones_path = self.data_dir / "milestones.csv"

        self.ensure_data_files()

    # ------------------------------------------------------------------
    # Initialization & Demo Data
    # ------------------------------------------------------------------
    def ensure_data_files(self) -> None:
        """Create CSV files with realistic demo data if any are missing."""
        required = [
            self.students_path,
            self.tasks_path,
            self.submissions_path,
            self.milestones_path,
        ]
        if not all(p.exists() for p in required):
            self.reset_demo_data()

    def reset_demo_data(self) -> None:
        """Populate all four CSV files with clean, consistent demo records."""
        students, tasks, submissions, milestones = self._build_demo_datasets()
        self._save_df(students, self.students_path, STUDENTS_COLUMNS)
        self._save_df(tasks, self.tasks_path, TASKS_COLUMNS)
        self._save_df(submissions, self.submissions_path, SUBMISSIONS_COLUMNS)
        self._save_df(milestones, self.milestones_path, MILESTONES_COLUMNS)

    def _build_demo_datasets(
        self,
    ) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
        """Generate realistic Data Alcott Systems internship cohort data."""
        students_rows: List[Dict[str, Any]] = [
            {
                "student_id": "DAS015035",
                "student_name": "Dharshan M.",
                "email": "dharshan.m@dataalcott.in",
                "track": "Applied AI & ML",
                "mentor": "Dr. Arvind Krishnan",
                "start_date": "2026-09-01",
                "end_date": "2026-12-31",
                "status": "Active",
            },
            {
                "student_id": "DAS015036",
                "student_name": "Ananya Sharma",
                "email": "ananya.sharma@dataalcott.in",
                "track": "Data Science",
                "mentor": "Dr. Arvind Krishnan",
                "start_date": "2026-09-01",
                "end_date": "2026-12-31",
                "status": "Active",
            },
            {
                "student_id": "DAS015037",
                "student_name": "Rohan Verma",
                "email": "rohan.verma@dataalcott.in",
                "track": "NLP Engineering",
                "mentor": "Priya Nair",
                "start_date": "2026-09-01",
                "end_date": "2026-12-31",
                "status": "Active",
            },
            {
                "student_id": "DAS015038",
                "student_name": "Sneha Patel",
                "email": "sneha.patel@dataalcott.in",
                "track": "Computer Vision",
                "mentor": "Karthik Rao",
                "start_date": "2026-09-07",
                "end_date": "2026-12-31",
                "status": "Active",
            },
            {
                "student_id": "DAS015039",
                "student_name": "Vikram Aditya",
                "email": "vikram.aditya@dataalcott.in",
                "track": "MLOps & Analytics",
                "mentor": "Priya Nair",
                "start_date": "2026-09-07",
                "end_date": "2026-12-31",
                "status": "Active",
            },
            {
                "student_id": "DAS015040",
                "student_name": "Meera Iyer",
                "email": "meera.iyer@dataalcott.in",
                "track": "Applied AI & ML",
                "mentor": "Dr. Arvind Krishnan",
                "start_date": "2026-09-01",
                "end_date": "2026-12-15",
                "status": "Active",
            },
            {
                "student_id": "DAS015041",
                "student_name": "Arjun Nair",
                "email": "arjun.nair@dataalcott.in",
                "track": "Data Science",
                "mentor": "Karthik Rao",
                "start_date": "2026-09-14",
                "end_date": "2026-12-31",
                "status": "Active",
            },
            {
                "student_id": "DAS015042",
                "student_name": "Kavya Reddy",
                "email": "kavya.reddy@dataalcott.in",
                "track": "NLP Engineering",
                "mentor": "Priya Nair",
                "start_date": "2026-09-14",
                "end_date": "2026-12-31",
                "status": "Active",
            },
            {
                "student_id": "DAS015043",
                "student_name": "Siddharth Menon",
                "email": "siddharth.menon@dataalcott.in",
                "track": "Computer Vision",
                "mentor": "Karthik Rao",
                "start_date": "2026-09-07",
                "end_date": "2026-12-31",
                "status": "Active",
            },
            {
                "student_id": "DAS015044",
                "student_name": "Pooja Kulkarni",
                "email": "pooja.kulkarni@dataalcott.in",
                "track": "MLOps & Analytics",
                "mentor": "Dr. Arvind Krishnan",
                "start_date": "2026-09-01",
                "end_date": "2026-12-20",
                "status": "Active",
            },
        ]

        # Task templates per student: (title, desc, difficulty, status, assigned, deadline, completed, score, review_status, note)
        task_specs: List[Tuple[str, str, str, str, str, str, str, str, Optional[float], str, str]] = [
            # Dharshan M. (DAS015035) - Lead Intern, strong performance (5/6 completed, 1 in progress)
            ("DAS015035", "Python & Pandas Data Pipeline Setup", "Build modular ETL pipeline for internship telemetry CSVs.", "Beginner", "Completed", "2026-09-08", "2026-09-18", "2026-09-16", 94.0, "Approved", "Clean modular ETL structure with schema checks."),
            ("DAS015035", "Exploratory Data Analysis & KPI Metrics", "Analyze student cohort distributions using NumPy & Pandas.", "Beginner", "Completed", "2026-09-20", "2026-10-02", "2026-09-30", 92.0, "Approved", "Thorough statistical summary and outlier checks."),
            ("DAS015035", "Interactive Plotly Visualization Suite", "Design interactive charts for task status and weekly velocity.", "Intermediate", "Completed", "2026-10-05", "2026-10-18", "2026-10-16", 95.0, "Approved", "Excellent SaaS color hierarchy and tooltips."),
            ("DAS015035", "At-Risk Detection Engine & Threshold Logic", "Implement configurable completion threshold alerts and recommendations.", "Intermediate", "Completed", "2026-10-20", "2026-11-05", "2026-11-03", 91.0, "Approved", "Actionable, deterministic risk rules validated."),
            ("DAS015035", "Automated PDF & Excel Reporting Engine", "Build ReportLab PDF and OpenPyXL multi-sheet exporters.", "Advanced", "Completed", "2026-11-06", "2026-11-24", "2026-11-22", 96.0, "Approved", "Production-grade report layout with embedded charts."),
            ("DAS015035", "Final AI-SS-009 Dashboard Packaging & QA", "Complete end-to-end QA, README docs, and demo validation.", "Advanced", "In Progress", "2026-11-25", "2026-12-06", "", None, "Under Review", "UI polish and automated pytest suite underway."),

            # Ananya Sharma (DAS015036) - High performer (5/5 completed)
            ("DAS015036", "SQL & CSV Data Normalization", "Standardize multi-source customer retention datasets.", "Beginner", "Completed", "2026-09-08", "2026-09-18", "2026-09-15", 96.0, "Approved", "Zero null leaks after normalization."),
            ("DAS015036", "Cohort Retention Statistical Study", "Compute 30/60/90-day cohort metrics with confidence intervals.", "Intermediate", "Completed", "2026-09-22", "2026-10-06", "2026-10-04", 93.0, "Approved", "Clear cohort heatmaps delivered."),
            ("DAS015036", "Feature Engineering Pipeline", "Create lag and rolling-window features for churn modeling.", "Intermediate", "Completed", "2026-10-10", "2026-10-25", "2026-10-23", 95.0, "Approved", "Well-documented feature dictionary."),
            ("DAS015036", "Gradient Boosting Benchmark", "Evaluate cross-validated ROC-AUC across baseline models.", "Advanced", "Completed", "2026-10-28", "2026-11-14", "2026-11-12", 97.0, "Approved", "Top cohort score on validation split."),
            ("DAS015036", "Executive Stakeholder Deck & Export", "Publish automated summary tables in Excel and PDF.", "Intermediate", "Completed", "2026-11-16", "2026-11-29", "2026-11-27", 94.0, "Approved", "Ready for executive review."),

            # Rohan Verma (DAS015037) - Steady / On Track (4/6 completed)
            ("DAS015037", "Text Preprocessing & Tokenization", "Implement regex cleaning and lemmatization utilities.", "Beginner", "Completed", "2026-09-09", "2026-09-19", "2026-09-18", 88.0, "Approved", "Handles noisy punctuation cleanly."),
            ("DAS015037", "TF-IDF Topic Clustering Baseline", "Cluster support tickets using TF-IDF and K-Means.", "Beginner", "Completed", "2026-09-21", "2026-10-05", "2026-10-05", 85.0, "Approved", "Good silhouette evaluation."),
            ("DAS015037", "Named Entity Extraction Evaluation", "Benchmark precision/recall on domain entity annotations.", "Intermediate", "Completed", "2026-10-08", "2026-10-24", "2026-10-22", 89.0, "Approved", "Strong error analysis section."),
            ("DAS015037", "Semantic Search Retrieval Prototype", "Build cosine similarity index over FAQ embeddings.", "Advanced", "Completed", "2026-10-26", "2026-11-15", "2026-11-14", 87.0, "Approved", "Fast retrieval latency under 50ms."),
            ("DAS015037", "RAG Prompt Guardrails Audit", "Test citation grounding and refusal behavior.", "Advanced", "Under Review", "2026-11-16", "2026-12-03", "", 84.0, "Under Review", "Submitted evaluation log; mentor reviewing."),
            ("DAS015037", "Deployment Containerization Notes", "Document inference dependencies and latency budget.", "Intermediate", "Not Started", "2026-11-26", "2026-12-12", "", None, "Under Review", "Scheduled for next sprint."),

            # Sneha Patel (DAS015038) - On Track (3/5 completed)
            ("DAS015038", "OpenCV Image Augmentation Pipeline", "Implement reproducible flip, crop, and lighting transforms.", "Beginner", "Completed", "2026-09-10", "2026-09-22", "2026-09-20", 90.0, "Approved", "Clean deterministic seed handling."),
            ("DAS015038", "Defect Dataset Annotation QA", "Audit bounding box labels for class imbalance.", "Beginner", "Completed", "2026-09-25", "2026-10-10", "2026-10-09", 88.0, "Approved", "Identified 4% mislabeled samples."),
            ("DAS015038", "CNN Baseline Classification Study", "Train transfer-learning baseline and log confusion matrix.", "Intermediate", "Completed", "2026-10-12", "2026-11-01", "2026-10-30", 86.0, "Approved", "Solid baseline accuracy at 91.2%."),
            ("DAS015038", "Inference Latency Profiling", "Profile batch vs single-frame throughput on CPU.", "Intermediate", "Under Review", "2026-11-03", "2026-11-28", "", 82.0, "Under Review", "Awaiting mentor sign-off on benchmark."),
            ("DAS015038", "Edge Quantization Report", "Compare FP32 vs INT8 model accuracy drop.", "Advanced", "In Progress", "2026-11-18", "2026-12-08", "", None, "Under Review", "Running INT8 calibration."),

            # Vikram Aditya (DAS015039) - At Risk (1/5 completed, overdue tasks)
            ("DAS015039", "Docker & Environment Reproducibility", "Standardize requirements pinning and health checks.", "Beginner", "Completed", "2026-09-10", "2026-09-24", "2026-09-27", 71.0, "Approved", "Submitted 3 days late; baseline passed."),
            ("DAS015039", "CI Test Automation Script", "Configure pytest checks for data validation modules.", "Beginner", "Under Review", "2026-09-28", "2026-10-15", "", 65.0, "Needs Revision", "Missing edge-case tests for empty CSVs."),
            ("DAS015039", "Model Registry Versioning Spec", "Draft schema for tracking model artifacts and metrics.", "Intermediate", "In Progress", "2026-10-16", "2026-11-10", "", None, "Needs Revision", "Overdue; needs mentor check-in."),
            ("DAS015039", "Drift Monitoring Alert Rules", "Implement PSI threshold calculation on batch inputs.", "Advanced", "Not Started", "2026-11-01", "2026-11-25", "", None, "Needs Revision", "Overdue; blocked on previous task."),
            ("DAS015039", "Capstone Observability Dashboard", "Build latency and error-rate telemetry panel.", "Advanced", "Not Started", "2026-11-18", "2026-12-10", "", None, "Under Review", "Pending earlier deliverables."),

            # Meera Iyer (DAS015040) - Strong On Track (4/5 completed)
            ("DAS015040", "Time-Series Resampling & Cleaning", "Handle irregular sensor intervals and missing timestamps.", "Beginner", "Completed", "2026-09-05", "2026-09-18", "2026-09-17", 91.0, "Approved", "Accurate interpolation validation."),
            ("DAS015040", "Seasonal Decomposition Analysis", "Extract trend and seasonality components for demand data.", "Intermediate", "Completed", "2026-09-20", "2026-10-08", "2026-10-07", 90.0, "Approved", "Clear visual decomposition plots."),
            ("DAS015040", "ARIMA vs Holt-Winters Benchmark", "Compare MAPE across rolling forecast origins.", "Intermediate", "Completed", "2026-10-10", "2026-10-28", "2026-10-26", 92.0, "Approved", "Well-structured backtesting harness."),
            ("DAS015040", "Anomaly Detection Thresholding", "Detect residual spikes using rolling z-scores.", "Advanced", "Completed", "2026-10-30", "2026-11-18", "2026-11-17", 89.0, "Approved", "Low false-positive rate achieved."),
            ("DAS015040", "Forecast Summary Report Pack", "Generate stakeholder PDF summary with charts.", "Intermediate", "In Progress", "2026-11-20", "2026-12-05", "", None, "Under Review", "Final chart formatting in progress."),

            # Arjun Nair (DAS015041) - At Risk (1/5 completed)
            ("DAS015041", "Statistical Hypothesis Testing Lab", "Run t-test and chi-square checks on A/B test logs.", "Beginner", "Completed", "2026-09-16", "2026-09-30", "2026-10-02", 74.0, "Approved", "Completed after brief deadline extension."),
            ("DAS015041", "Customer Segmentation Clustering", "Perform RFM feature scaling and cluster profiling.", "Intermediate", "In Progress", "2026-10-04", "2026-10-25", "", None, "Needs Revision", "Overdue; cluster interpretation incomplete."),
            ("DAS015041", "Outlier & Missing Value Audit", "Design automated imputation rules for survey data.", "Beginner", "Not Started", "2026-10-26", "2026-11-14", "", None, "Needs Revision", "Overdue; requires immediate kickoff."),
            ("DAS015041", "Interactive KPI Scorecard", "Build summary metrics table with filter controls.", "Intermediate", "Not Started", "2026-11-10", "2026-12-04", "", None, "Under Review", "Due in 3 days."),
            ("DAS015041", "Final Business Insights Brief", "Summarize actionable findings in PDF format.", "Advanced", "Not Started", "2026-11-22", "2026-12-15", "", None, "Under Review", "Awaiting prior milestones."),

            # Kavya Reddy (DAS015042) - Needs Attention / Borderline (2/5 completed)
            ("DAS015042", "Corpus Deduplication Script", "Remove near-duplicate documents via MinHash.", "Beginner", "Completed", "2026-09-16", "2026-09-29", "2026-09-28", 83.0, "Approved", "Reduced corpus redundancy by 18%."),
            ("DAS015042", "Sentiment Classifier Baseline", "Train logistic regression baseline on labeled reviews.", "Beginner", "Completed", "2026-10-01", "2026-10-18", "2026-10-19", 80.0, "Approved", "Good macro-F1 baseline."),
            ("DAS015042", "Multilingual Tokenizer Benchmark", "Compare subword fertility across 3 languages.", "Intermediate", "Under Review", "2026-10-20", "2026-11-12", "", 78.0, "Under Review", "Submitted; minor formatting tweaks requested."),
            ("DAS015042", "Zero-Shot Classification Audit", "Evaluate label calibration across imbalanced classes.", "Advanced", "In Progress", "2026-11-10", "2026-11-29", "", None, "Under Review", "Slightly overdue; final run executing."),
            ("DAS015042", "NLP Pipeline Documentation", "Write API reference and evaluation summary.", "Intermediate", "Not Started", "2026-11-24", "2026-12-14", "", None, "Under Review", "Upcoming deliverable."),

            # Siddharth Menon (DAS015043) - On Track (3/4 completed)
            ("DAS015043", "Image Quality & Blur Detector", "Implement Laplacian variance filter for camera frames.", "Beginner", "Completed", "2026-09-12", "2026-09-26", "2026-09-24", 89.0, "Approved", "Accurate threshold calibration."),
            ("DAS015043", "Object Detection IoU Evaluator", "Compute mAP@0.5 across validation predictions.", "Intermediate", "Completed", "2026-09-28", "2026-10-16", "2026-10-15", 87.0, "Approved", "Matches standard COCO IoU logic."),
            ("DAS015043", "Video Frame Sampling Pipeline", "Extract keyframe candidates with scene-change checks.", "Intermediate", "Completed", "2026-10-18", "2026-11-08", "2026-11-06", 90.0, "Approved", "Reduced redundant frames by 62%."),
            ("DAS015043", "Real-Time Tracking Benchmark", "Evaluate ByteTrack stability under occlusion.", "Advanced", "In Progress", "2026-11-10", "2026-12-07", "", None, "Under Review", "Testing occlusion recovery metrics."),

            # Pooja Kulkarni (DAS015044) - At Risk (1/4 completed)
            ("DAS015044", "Telemetry Schema Validation", "Validate incoming JSON event payloads with rules.", "Beginner", "Completed", "2026-09-08", "2026-09-22", "2026-09-25", 72.0, "Approved", "Passed after schema fixes."),
            ("DAS015044", "Automated Weekly Digest Script", "Aggregate weekly metrics into summary CSV.", "Intermediate", "In Progress", "2026-09-28", "2026-10-20", "", None, "Needs Revision", "Overdue; date parsing issue reported."),
            ("DAS015044", "Pipeline Error Alerting Hook", "Log failed batch runs with retry counters.", "Intermediate", "Not Started", "2026-10-24", "2026-11-18", "", None, "Needs Revision", "Overdue; pending digest script."),
            ("DAS015044", "Operational Runbook & Export", "Document recovery procedures and Excel export.", "Advanced", "Not Started", "2026-11-19", "2026-12-09", "", None, "Under Review", "Scheduled before mid-Dec."),
        ]

        tasks_rows: List[Dict[str, Any]] = []
        submissions_rows: List[Dict[str, Any]] = []

        for idx, spec in enumerate(task_specs, start=1001):
            (
                sid,
                title,
                desc,
                difficulty,
                status,
                assigned_dt,
                deadline_dt,
                completed_dt,
                score,
                review_status,
                note,
            ) = spec
            task_id = f"TSK-{idx}"
            tasks_rows.append(
                {
                    "task_id": task_id,
                    "title": title,
                    "description": desc,
                    "student_id": sid,
                    "difficulty": difficulty,
                    "status": status,
                    "assigned_date": assigned_dt,
                    "deadline": deadline_dt,
                    "completed_date": completed_dt,
                    "max_score": 100,
                }
            )
            if status in {"Completed", "Under Review"} or score is not None:
                sub_date = completed_dt if completed_dt else deadline_dt
                # Keep Under Review submissions dated realistically near late Nov
                if status == "Under Review":
                    sub_date = min(deadline_dt, "2026-11-28")
                submissions_rows.append(
                    {
                        "submission_id": f"SUB-{idx + 1000}",
                        "task_id": task_id,
                        "student_id": sid,
                        "submitted_date": sub_date,
                        "score": score if score is not None else "",
                        "review_status": review_status,
                        "remarks": note,
                        "activity_note": f"{status}: {title}",
                    }
                )

        # Build realistic milestones for all 10 students
        milestone_rows: List[Dict[str, Any]] = []
        m_counter = 3001
        target_offsets = [0, 18, 42, 62, 92, 115]

        # Precompute completed count per student from tasks_rows
        completed_by_student: Dict[str, List[str]] = {}
        for t in tasks_rows:
            if t["status"] == "Completed":
                completed_by_student.setdefault(t["student_id"], []).append(
                    t["completed_date"]
                )

        for stu in students_rows:
            sid = stu["student_id"]
            start_d = parse_iso_date(stu["start_date"]) or date(2026, 9, 1)
            end_d = parse_iso_date(stu["end_date"]) or date(2026, 12, 31)
            comp_dates = sorted([d for d in completed_by_student.get(sid, []) if d])
            n_comp = len(comp_dates)

            for m_idx, m_name in enumerate(MILESTONE_NAMES):
                target_d = min(start_d + timedelta(days=target_offsets[m_idx]), end_d)
                m_status = "Pending"
                achieved_d = ""
                notes = "Scheduled milestone"

                if m_name == "Internship Registration":
                    m_status = "Achieved"
                    achieved_d = stu["start_date"]
                    notes = "Onboarding and credentials verified."
                elif m_name == "First Task Completion":
                    if n_comp >= 1:
                        m_status = "Achieved"
                        achieved_d = comp_dates[0]
                        notes = "First assigned task completed and approved."
                    else:
                        m_status = "In Progress"
                        notes = "Working toward first task sign-off."
                elif m_name == "First Project Submission":
                    if n_comp >= 2:
                        m_status = "Achieved"
                        achieved_d = comp_dates[1]
                        notes = "Core technical module submitted."
                    elif n_comp == 1:
                        m_status = "In Progress"
                        notes = "Draft project deliverable underway."
                elif m_name == "Mid-Internship Evaluation":
                    if n_comp >= 3:
                        m_status = "Achieved"
                        achieved_d = comp_dates[2]
                        notes = "Mid-point mentor review completed."
                    elif n_comp == 2:
                        m_status = "In Progress"
                        notes = "Mid-term evaluation review scheduled."
                elif m_name == "Final Project Submission":
                    if n_comp >= 5:
                        m_status = "Achieved"
                        achieved_d = comp_dates[4]
                        notes = "Final capstone deliverable submitted."
                    elif n_comp >= 3:
                        m_status = "In Progress"
                        notes = "Final deliverable in active development."
                elif m_name == "Internship Completion":
                    # Only Ananya completed 100% of tasks in demo data; Dharshan is finishing last task
                    if sid == "DAS015036":
                        m_status = "Achieved"
                        achieved_d = comp_dates[-1]
                        notes = "All tasks completed; final sign-off granted."
                    elif n_comp >= 4:
                        m_status = "In Progress"
                        notes = "Awaiting final task completion for sign-off."

                milestone_rows.append(
                    {
                        "milestone_id": f"MLS-{m_counter}",
                        "student_id": sid,
                        "milestone_name": m_name,
                        "status": m_status,
                        "target_date": target_d.isoformat(),
                        "achieved_date": achieved_d,
                        "notes": notes,
                    }
                )
                m_counter += 1

        return (
            pd.DataFrame(students_rows, columns=STUDENTS_COLUMNS),
            pd.DataFrame(tasks_rows, columns=TASKS_COLUMNS),
            pd.DataFrame(submissions_rows, columns=SUBMISSIONS_COLUMNS),
            pd.DataFrame(milestone_rows, columns=MILESTONES_COLUMNS),
        )

    # ------------------------------------------------------------------
    # Safe CSV Load / Save & Sanitization
    # ------------------------------------------------------------------
    def _save_df(self, df: pd.DataFrame, path: Path, columns: List[str]) -> None:
        out = df.copy()
        for col in columns:
            if col not in out.columns:
                out[col] = ""
        out = out[columns]
        out.to_csv(path, index=False)

    def load_students(self) -> pd.DataFrame:
        self.ensure_data_files()
        df = pd.read_csv(self.students_path, dtype=str).fillna("")
        for col in STUDENTS_COLUMNS:
            if col not in df.columns:
                df[col] = ""
        df = df[STUDENTS_COLUMNS].copy()
        df["student_id"] = df["student_id"].str.strip().str.upper()
        df["student_name"] = df["student_name"].str.strip()
        df["email"] = df["email"].str.strip()
        df["track"] = df["track"].replace("", "Applied AI & ML")
        df["mentor"] = df["mentor"].replace("", "Assigned Mentor")
        df["status"] = df["status"].replace("", "Active")
        df["start_date"] = df["start_date"].apply(format_iso_date)
        df["end_date"] = df["end_date"].apply(format_iso_date)
        df = df[df["student_id"] != ""].drop_duplicates(subset=["student_id"], keep="first")
        return df.reset_index(drop=True)

    def load_tasks(self) -> pd.DataFrame:
        self.ensure_data_files()
        df = pd.read_csv(self.tasks_path, dtype=str).fillna("")
        for col in TASKS_COLUMNS:
            if col not in df.columns:
                df[col] = ""
        df = df[TASKS_COLUMNS].copy()
        df["task_id"] = df["task_id"].str.strip().str.upper()
        df["student_id"] = df["student_id"].str.strip().str.upper()
        df["title"] = df["title"].str.strip()
        df["description"] = df["description"].str.strip()
        df["difficulty"] = df["difficulty"].apply(
            lambda x: x if x in TASK_DIFFICULTIES else "Intermediate"
        )
        df["status"] = df["status"].apply(
            lambda x: x if x in TASK_STATUSES else "Not Started"
        )
        df["assigned_date"] = df["assigned_date"].apply(format_iso_date)
        df["deadline"] = df["deadline"].apply(format_iso_date)
        df["completed_date"] = df["completed_date"].apply(format_iso_date)
        df["max_score"] = pd.to_numeric(df["max_score"], errors="coerce").fillna(100).clip(1, 100)
        df = df[df["task_id"] != ""].drop_duplicates(subset=["task_id"], keep="first")
        return df.reset_index(drop=True)

    def load_submissions(self) -> pd.DataFrame:
        self.ensure_data_files()
        df = pd.read_csv(self.submissions_path, dtype=str).fillna("")
        for col in SUBMISSIONS_COLUMNS:
            if col not in df.columns:
                df[col] = ""
        df = df[SUBMISSIONS_COLUMNS].copy()
        df["submission_id"] = df["submission_id"].str.strip().str.upper()
        df["task_id"] = df["task_id"].str.strip().str.upper()
        df["student_id"] = df["student_id"].str.strip().str.upper()
        df["submitted_date"] = df["submitted_date"].apply(format_iso_date)
        df["score"] = pd.to_numeric(df["score"], errors="coerce")
        df.loc[df["score"].notna(), "score"] = df.loc[df["score"].notna(), "score"].clip(0, 100)
        df["review_status"] = df["review_status"].apply(
            lambda x: x if x in REVIEW_STATUSES else "Under Review"
        )
        df["remarks"] = df["remarks"].str.strip()
        df["activity_note"] = df["activity_note"].str.strip()
        df = df[df["submission_id"] != ""].drop_duplicates(subset=["submission_id"], keep="first")
        return df.reset_index(drop=True)

    def load_milestones(self) -> pd.DataFrame:
        self.ensure_data_files()
        df = pd.read_csv(self.milestones_path, dtype=str).fillna("")
        for col in MILESTONES_COLUMNS:
            if col not in df.columns:
                df[col] = ""
        df = df[MILESTONES_COLUMNS].copy()
        df["milestone_id"] = df["milestone_id"].str.strip().str.upper()
        df["student_id"] = df["student_id"].str.strip().str.upper()
        df["milestone_name"] = df["milestone_name"].str.strip()
        df["status"] = df["status"].apply(
            lambda x: x if x in MILESTONE_STATUSES else "Pending"
        )
        df["target_date"] = df["target_date"].apply(format_iso_date)
        df["achieved_date"] = df["achieved_date"].apply(format_iso_date)
        df["notes"] = df["notes"].str.strip()
        df = df[df["milestone_id"] != ""].drop_duplicates(subset=["milestone_id"], keep="first")
        return df.reset_index(drop=True)

    def load_all(self) -> Dict[str, pd.DataFrame]:
        """Return all four normalized datasets as a dictionary."""
        return {
            "students": self.load_students(),
            "tasks": self.load_tasks(),
            "submissions": self.load_submissions(),
            "milestones": self.load_milestones(),
        }

    # ------------------------------------------------------------------
    # ID Generation
    # ------------------------------------------------------------------
    @staticmethod
    def _next_prefixed_id(series: pd.Series, prefix: str, start: int) -> str:
        max_num = start - 1
        for val in series.dropna().astype(str):
            m = re.search(r"(\d+)$", val.strip())
            if m:
                max_num = max(max_num, int(m.group(1)))
        return f"{prefix}{max_num + 1}"

    # ------------------------------------------------------------------
    # Student CRUD
    # ------------------------------------------------------------------
    def add_student(
        self,
        student_id: str,
        student_name: str,
        email: str,
        start_date: Any,
        end_date: Any,
        track: str = "Applied AI & ML",
        mentor: str = "Dr. Arvind Krishnan",
        status: str = "Active",
    ) -> str:
        """Validate and persist a new student plus default milestones."""
        sid = (student_id or "").strip().upper()
        name = (student_name or "").strip()
        mail = (email or "").strip()
        s_date = parse_iso_date(start_date)
        e_date = parse_iso_date(end_date)

        if not sid:
            raise ValidationError("Student ID is required.")
        if not re.match(r"^[A-Z0-9_-]{3,20}$", sid):
            raise ValidationError(
                "Student ID must be 3–20 alphanumeric characters (e.g., DAS015045)."
            )
        if not name:
            raise ValidationError("Student Name is required.")
        if not validate_email(mail):
            raise ValidationError("Please enter a valid email address.")
        if not s_date or not e_date:
            raise ValidationError("Valid Start Date and End Date are required.")
        if e_date < s_date:
            raise ValidationError("Internship End Date cannot be earlier than Start Date.")

        students_df = self.load_students()
        if sid in set(students_df["student_id"].str.upper()):
            raise ValidationError(f"Duplicate Student ID '{sid}' already exists.")

        new_row = pd.DataFrame(
            [
                {
                    "student_id": sid,
                    "student_name": name,
                    "email": mail,
                    "track": track.strip() or "Applied AI & ML",
                    "mentor": mentor.strip() or "Assigned Mentor",
                    "start_date": s_date.isoformat(),
                    "end_date": e_date.isoformat(),
                    "status": status.strip() or "Active",
                }
            ]
        )
        students_df = pd.concat([students_df, new_row], ignore_index=True)
        self._save_df(students_df, self.students_path, STUDENTS_COLUMNS)

        # Automatically initialize standard internship milestones for consistency
        milestones_df = self.load_milestones()
        target_offsets = [0, 18, 42, 62, 92, 115]
        new_milestones = []
        existing_ids = milestones_df["milestone_id"]
        next_num = 3001
        for val in existing_ids.dropna().astype(str):
            m = re.search(r"(\d+)$", val)
            if m:
                next_num = max(next_num, int(m.group(1)) + 1)

        for idx, m_name in enumerate(MILESTONE_NAMES):
            target_d = min(s_date + timedelta(days=target_offsets[idx]), e_date)
            is_reg = m_name == "Internship Registration"
            new_milestones.append(
                {
                    "milestone_id": f"MLS-{next_num + idx}",
                    "student_id": sid,
                    "milestone_name": m_name,
                    "status": "Achieved" if is_reg else "Pending",
                    "target_date": target_d.isoformat(),
                    "achieved_date": s_date.isoformat() if is_reg else "",
                    "notes": "Onboarding registered." if is_reg else "Scheduled milestone",
                }
            )
        milestones_df = pd.concat(
            [milestones_df, pd.DataFrame(new_milestones)], ignore_index=True
        )
        self._save_df(milestones_df, self.milestones_path, MILESTONES_COLUMNS)
        return sid

    def update_student(
        self,
        student_id: str,
        student_name: str,
        email: str,
        start_date: Any,
        end_date: Any,
        track: str,
        mentor: str,
        status: str,
    ) -> None:
        """Update an existing student's profile details."""
        sid = (student_id or "").strip().upper()
        name = (student_name or "").strip()
        mail = (email or "").strip()
        s_date = parse_iso_date(start_date)
        e_date = parse_iso_date(end_date)

        if not name:
            raise ValidationError("Student Name cannot be empty.")
        if not validate_email(mail):
            raise ValidationError("Please enter a valid email address.")
        if not s_date or not e_date:
            raise ValidationError("Valid Start Date and End Date are required.")
        if e_date < s_date:
            raise ValidationError("Internship End Date cannot be earlier than Start Date.")

        students_df = self.load_students()
        mask = students_df["student_id"] == sid
        if not mask.any():
            raise ValidationError(f"Student '{sid}' not found.")

        students_df.loc[mask, "student_name"] = name
        students_df.loc[mask, "email"] = mail
        students_df.loc[mask, "track"] = track.strip() or "Applied AI & ML"
        students_df.loc[mask, "mentor"] = mentor.strip() or "Assigned Mentor"
        students_df.loc[mask, "start_date"] = s_date.isoformat()
        students_df.loc[mask, "end_date"] = e_date.isoformat()
        students_df.loc[mask, "status"] = status.strip() or "Active"
        self._save_df(students_df, self.students_path, STUDENTS_COLUMNS)

    def delete_student(self, student_id: str) -> None:
        """Delete a student and cascade-delete their tasks, submissions, and milestones."""
        sid = (student_id or "").strip().upper()
        students_df = self.load_students()
        if sid not in set(students_df["student_id"]):
            raise ValidationError(f"Student '{sid}' not found.")

        students_df = students_df[students_df["student_id"] != sid]
        tasks_df = self.load_tasks()
        tasks_df = tasks_df[tasks_df["student_id"] != sid]
        submissions_df = self.load_submissions()
        submissions_df = submissions_df[submissions_df["student_id"] != sid]
        milestones_df = self.load_milestones()
        milestones_df = milestones_df[milestones_df["student_id"] != sid]

        self._save_df(students_df, self.students_path, STUDENTS_COLUMNS)
        self._save_df(tasks_df, self.tasks_path, TASKS_COLUMNS)
        self._save_df(submissions_df, self.submissions_path, SUBMISSIONS_COLUMNS)
        self._save_df(milestones_df, self.milestones_path, MILESTONES_COLUMNS)

    # ------------------------------------------------------------------
    # Task & Submission CRUD
    # ------------------------------------------------------------------
    def add_task(
        self,
        title: str,
        description: str,
        student_id: str,
        difficulty: str,
        status: str,
        assigned_date: Any,
        deadline: Any,
        score: Optional[float] = None,
        remarks: str = "",
    ) -> str:
        """Create a new task assigned to an existing student."""
        sid = (student_id or "").strip().upper()
        clean_title = (title or "").strip()
        clean_desc = (description or "").strip()
        a_date = parse_iso_date(assigned_date)
        d_date = parse_iso_date(deadline)

        if not clean_title:
            raise ValidationError("Task title is required.")
        if difficulty not in TASK_DIFFICULTIES:
            raise ValidationError(f"Difficulty must be one of {TASK_DIFFICULTIES}.")
        if status not in TASK_STATUSES:
            raise ValidationError(f"Status must be one of {TASK_STATUSES}.")
        if not a_date or not d_date:
            raise ValidationError("Valid Assigned Date and Deadline are required.")
        if d_date < a_date:
            raise ValidationError("Task deadline cannot be earlier than assigned date.")

        students_df = self.load_students()
        if sid not in set(students_df["student_id"]):
            raise ValidationError(f"Assigned student '{sid}' does not exist.")

        if score is not None and not (0 <= float(score) <= 100):
            raise ValidationError("Score must be between 0 and 100.")

        tasks_df = self.load_tasks()
        task_id = self._next_prefixed_id(tasks_df["task_id"], "TSK-", 1001)
        comp_date = date.today().isoformat() if status == "Completed" else ""

        new_task = pd.DataFrame(
            [
                {
                    "task_id": task_id,
                    "title": clean_title,
                    "description": clean_desc or "Assigned internship deliverable.",
                    "student_id": sid,
                    "difficulty": difficulty,
                    "status": status,
                    "assigned_date": a_date.isoformat(),
                    "deadline": d_date.isoformat(),
                    "completed_date": comp_date,
                    "max_score": 100,
                }
            ]
        )
        tasks_df = pd.concat([tasks_df, new_task], ignore_index=True)
        self._save_df(tasks_df, self.tasks_path, TASKS_COLUMNS)

        if status in {"Completed", "Under Review"} or score is not None:
            self._upsert_task_submission(
                task_id=task_id,
                student_id=sid,
                title=clean_title,
                status=status,
                score=score,
                remarks=remarks,
                submitted_date=comp_date or date.today().isoformat(),
            )
        self._sync_first_completion_milestone(sid)
        return task_id

    def update_task(
        self,
        task_id: str,
        title: str,
        description: str,
        student_id: str,
        difficulty: str,
        status: str,
        assigned_date: Any,
        deadline: Any,
        completed_date: Any = None,
        score: Optional[float] = None,
        remarks: str = "",
    ) -> None:
        """Update task fields and synchronize submission & milestone state."""
        tid = (task_id or "").strip().upper()
        sid = (student_id or "").strip().upper()
        clean_title = (title or "").strip()
        a_date = parse_iso_date(assigned_date)
        d_date = parse_iso_date(deadline)

        if not clean_title:
            raise ValidationError("Task title cannot be empty.")
        if difficulty not in TASK_DIFFICULTIES:
            raise ValidationError(f"Difficulty must be one of {TASK_DIFFICULTIES}.")
        if status not in TASK_STATUSES:
            raise ValidationError(f"Status must be one of {TASK_STATUSES}.")
        if not a_date or not d_date:
            raise ValidationError("Valid Assigned Date and Deadline are required.")
        if d_date < a_date:
            raise ValidationError("Task deadline cannot be earlier than assigned date.")

        students_df = self.load_students()
        if sid not in set(students_df["student_id"]):
            raise ValidationError(f"Assigned student '{sid}' does not exist.")

        if score is not None and not (0 <= float(score) <= 100):
            raise ValidationError("Score must be between 0 and 100.")

        tasks_df = self.load_tasks()
        mask = tasks_df["task_id"] == tid
        if not mask.any():
            raise ValidationError(f"Task '{tid}' not found.")

        existing_comp = tasks_df.loc[mask, "completed_date"].iloc[0]
        if status == "Completed":
            comp_str = format_iso_date(completed_date) or existing_comp or date.today().isoformat()
        else:
            comp_str = ""

        tasks_df.loc[mask, "title"] = clean_title
        tasks_df.loc[mask, "description"] = (description or "").strip() or "Assigned internship deliverable."
        tasks_df.loc[mask, "student_id"] = sid
        tasks_df.loc[mask, "difficulty"] = difficulty
        tasks_df.loc[mask, "status"] = status
        tasks_df.loc[mask, "assigned_date"] = a_date.isoformat()
        tasks_df.loc[mask, "deadline"] = d_date.isoformat()
        tasks_df.loc[mask, "completed_date"] = comp_str
        self._save_df(tasks_df, self.tasks_path, TASKS_COLUMNS)

        if status in {"Completed", "Under Review"} or score is not None:
            self._upsert_task_submission(
                task_id=tid,
                student_id=sid,
                title=clean_title,
                status=status,
                score=score,
                remarks=remarks,
                submitted_date=comp_str or date.today().isoformat(),
            )
        self._sync_first_completion_milestone(sid)

    def delete_task(self, task_id: str) -> None:
        """Delete a task and any associated submissions."""
        tid = (task_id or "").strip().upper()
        tasks_df = self.load_tasks()
        if tid not in set(tasks_df["task_id"]):
            raise ValidationError(f"Task '{tid}' not found.")

        tasks_df = tasks_df[tasks_df["task_id"] != tid]
        submissions_df = self.load_submissions()
        submissions_df = submissions_df[submissions_df["task_id"] != tid]

        self._save_df(tasks_df, self.tasks_path, TASKS_COLUMNS)
        self._save_df(submissions_df, self.submissions_path, SUBMISSIONS_COLUMNS)

    def _upsert_task_submission(
        self,
        task_id: str,
        student_id: str,
        title: str,
        status: str,
        score: Optional[float],
        remarks: str,
        submitted_date: str,
    ) -> None:
        """Create or update the submission entry linked to a task."""
        submissions_df = self.load_submissions()
        mask = submissions_df["task_id"] == task_id
        review_status = "Approved" if status == "Completed" else "Under Review"
        note = f"{status}: {title}"

        if mask.any():
            submissions_df.loc[mask, "student_id"] = student_id
            submissions_df.loc[mask, "submitted_date"] = submitted_date
            if score is not None:
                submissions_df.loc[mask, "score"] = float(score)
            submissions_df.loc[mask, "review_status"] = review_status
            if remarks.strip():
                submissions_df.loc[mask, "remarks"] = remarks.strip()
            submissions_df.loc[mask, "activity_note"] = note
        else:
            sub_id = self._next_prefixed_id(submissions_df["submission_id"], "SUB-", 2001)
            new_sub = pd.DataFrame(
                [
                    {
                        "submission_id": sub_id,
                        "task_id": task_id,
                        "student_id": student_id,
                        "submitted_date": submitted_date,
                        "score": float(score) if score is not None else np.nan,
                        "review_status": review_status,
                        "remarks": remarks.strip() or f"Task marked {status}.",
                        "activity_note": note,
                    }
                ]
            )
            submissions_df = pd.concat([submissions_df, new_sub], ignore_index=True)

        self._save_df(submissions_df, self.submissions_path, SUBMISSIONS_COLUMNS)

    # ------------------------------------------------------------------
    # Milestone CRUD & Synchronization
    # ------------------------------------------------------------------
    def _sync_first_completion_milestone(self, student_id: str) -> None:
        """Automatically mark First Task Completion if student has >=1 completed task."""
        tasks_df = self.load_tasks()
        comp = tasks_df[
            (tasks_df["student_id"] == student_id) & (tasks_df["status"] == "Completed")
        ]
        if comp.empty:
            return
        earliest = sorted([d for d in comp["completed_date"] if d])
        achieved_dt = earliest[0] if earliest else date.today().isoformat()

        milestones_df = self.load_milestones()
        mask = (
            (milestones_df["student_id"] == student_id)
            & (milestones_df["milestone_name"] == "First Task Completion")
            & (milestones_df["status"] != "Achieved")
        )
        if mask.any():
            milestones_df.loc[mask, "status"] = "Achieved"
            milestones_df.loc[mask, "achieved_date"] = achieved_dt
            milestones_df.loc[mask, "notes"] = "Auto-verified upon first completed task."
            self._save_df(milestones_df, self.milestones_path, MILESTONES_COLUMNS)

    def add_milestone(
        self,
        student_id: str,
        milestone_name: str,
        status: str,
        target_date: Any,
        achieved_date: Any = None,
        notes: str = "",
    ) -> str:
        """Add a custom or standard milestone for a student."""
        sid = (student_id or "").strip().upper()
        m_name = (milestone_name or "").strip()
        t_date = parse_iso_date(target_date)
        a_date = parse_iso_date(achieved_date)

        if not m_name:
            raise ValidationError("Milestone name is required.")
        if status not in MILESTONE_STATUSES:
            raise ValidationError(f"Milestone status must be one of {MILESTONE_STATUSES}.")
        if not t_date:
            raise ValidationError("Valid Target Date is required.")
        students_df = self.load_students()
        if sid not in set(students_df["student_id"]):
            raise ValidationError(f"Student '{sid}' does not exist.")

        ach_str = a_date.isoformat() if a_date else (date.today().isoformat() if status == "Achieved" else "")
        milestones_df = self.load_milestones()
        mid = self._next_prefixed_id(milestones_df["milestone_id"], "MLS-", 3001)

        new_row = pd.DataFrame(
            [
                {
                    "milestone_id": mid,
                    "student_id": sid,
                    "milestone_name": m_name,
                    "status": status,
                    "target_date": t_date.isoformat(),
                    "achieved_date": ach_str,
                    "notes": notes.strip() or "Tracked internship milestone.",
                }
            ]
        )
        milestones_df = pd.concat([milestones_df, new_row], ignore_index=True)
        self._save_df(milestones_df, self.milestones_path, MILESTONES_COLUMNS)
        return mid

    def update_milestone(
        self,
        milestone_id: str,
        status: str,
        target_date: Any,
        achieved_date: Any = None,
        notes: str = "",
    ) -> None:
        """Update milestone status, dates, and mentor notes."""
        mid = (milestone_id or "").strip().upper()
        if status not in MILESTONE_STATUSES:
            raise ValidationError(f"Milestone status must be one of {MILESTONE_STATUSES}.")
        t_date = parse_iso_date(target_date)
        if not t_date:
            raise ValidationError("Valid Target Date is required.")
        a_date = parse_iso_date(achieved_date)

        milestones_df = self.load_milestones()
        mask = milestones_df["milestone_id"] == mid
        if not mask.any():
            raise ValidationError(f"Milestone '{mid}' not found.")

        ach_str = ""
        if status == "Achieved":
            existing_ach = milestones_df.loc[mask, "achieved_date"].iloc[0]
            ach_str = a_date.isoformat() if a_date else (existing_ach or date.today().isoformat())

        milestones_df.loc[mask, "status"] = status
        milestones_df.loc[mask, "target_date"] = t_date.isoformat()
        milestones_df.loc[mask, "achieved_date"] = ach_str
        milestones_df.loc[mask, "notes"] = notes.strip() or "Updated milestone status."
        self._save_df(milestones_df, self.milestones_path, MILESTONES_COLUMNS)
