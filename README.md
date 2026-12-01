# AI Internship Progress Tracker

**Internship Task ID:** `AI-SS-009`  
**Company:** Data Alcott Systems  
**Student Name:** Dharshan M.  
**Student Code:** `DAS015035`

---

## Overview

The **AI Internship Progress Tracker** is an interactive, SaaS-style internship analytics and progress monitoring platform built with Python, Streamlit, Pandas, NumPy, Plotly, Matplotlib, ReportLab, and OpenPyXL. It enables mentors and coordinators to monitor intern performance, track deliverables and deadlines, manage milestones, detect at-risk interns early, and export executive PDF, Excel, and CSV reports—backed cleanly by structured CSV storage without requiring a database server.

---

## Problem Statement

Managing an internship cohort across multiple technical tracks involves tracking dozens of tasks, submission evaluations, approaching deadlines, and milestone sign-offs. Spreadsheets and ad-hoc checklists quickly become fragmented, making it difficult to:

- Compute accurate, real-time completion percentages per intern and across the cohort.
- Spot overdue deliverables and identify interns falling behind before final evaluations.
- Maintain referential consistency between student rosters, assigned tasks, graded submissions, and milestones.
- Produce standardized, presentation-ready PDF and Excel progress reports on demand.

---

## Objectives

1. **Centralized Tracking:** Provide full CRUD management for interns, tasks, submissions, and internship milestones using persistent CSV storage with strict validation.
2. **Dynamic Analytics:** Dynamically calculate KPIs, completion rates (`Completion Rate = (Completed Tasks / Total Assigned Tasks) × 100`), student rankings, weekly progress velocity, and difficulty breakdowns.
3. **Proactive Risk Detection:** Automatically flag students below a configurable completion threshold and generate actionable, data-driven mentor recommendations.
4. **Executive Reporting:** Generate downloadable ReportLab PDF reports (with embedded Matplotlib charts), formatted multi-sheet OpenPyXL Excel workbooks, and clean CSV exports.
5. **Professional UI/UX:** Deliver a responsive dark-navy and crisp-white SaaS dashboard experience with subtle blue accents.

---

## Technologies Used

| Category | Technology | Purpose |
| :--- | :--- | :--- |
| **Core Language** | Python 3.12+ | Modular application logic and data validation |
| **Web Dashboard** | Streamlit | Interactive multi-page SaaS web interface |
| **Data Processing** | Pandas, NumPy | CSV ingestion, aggregation, KPI & ranking computation |
| **Interactive Charts** | Plotly | Interactive donut, pie, bar, line, and stacked charts |
| **Static Charts** | Matplotlib | High-DPI PNG chart exports and PDF report visuals |
| **PDF Generation** | ReportLab | Branded executive PDF reports with tables and charts |
| **Excel Export** | OpenPyXL | Styled multi-sheet `.xlsx` analytics workbooks |
| **Data Storage** | CSV | Portable, persistent storage across 4 normalized files |
| **Testing** | Pytest | Automated unit, integration, and Streamlit UI smoke tests |

---

## Key Features

- **Overview Dashboard:** 8 dynamic KPI cards (`Total Students`, `Total Tasks`, `Completed Tasks`, `Tasks In Progress`, `Pending Tasks`, `Average Completion Rate`, `Average Performance Score`, `Students At Risk`), interactive Plotly charts, and a live recent activity feed.
- **Student Management:** Register new interns (with duplicate ID prevention, email/date validation, and auto-initialized milestones), search by name or ID, filter by progress status, edit/delete records, and inspect individual student profiles.
- **Task Management & Deadline Monitoring:** Assign tasks across `Beginner`, `Intermediate`, and `Advanced` tiers, track statuses (`Not Started`, `In Progress`, `Under Review`, `Completed`), record evaluation scores, and monitor `Overdue` / `Due Soon` / `Upcoming` deadlines.
- **Progress Tracking & Milestone Management:** Individual progress cards with visual bars, milestone tracking (`Internship Registration` through `Internship Completion`), and automatic milestone verification upon first task completion.
- **Analytics & At-Risk Identification:** Interactive Plotly visualizations, downloadable high-DPI Matplotlib PNG charts, composite performance leaderboard, configurable at-risk threshold slider with tailored recommendations, plus a clearly labeled `[Experimental]` linear pace extrapolation view with documented limitations.
- **Report Generation Center:** Export 5 distinct ReportLab PDF reports, a formatted 7-sheet OpenPyXL Excel workbook, and CSV datasets.
- **Data Integrity & Demo Controls:** Automatic CSV creation on first run, date range filtering, and safe two-step demo data reset.

---

## Project Folder Structure

```text
AI-Internship-Progress-Tracker/
├── app.py                          # Main Streamlit dashboard application
├── requirements.txt                # Pinned Python dependencies
├── README.md                       # Project documentation
├── .streamlit/
│   └── config.toml                 # Streamlit theme and server settings
├── assets/
│   └── logo.svg                    # Data Alcott Systems brand mark
├── data/
│   ├── students.csv                # Registered student profiles
│   ├── tasks.csv                   # Assigned tasks, deadlines, statuses
│   ├── submissions.csv             # Evaluation scores and review logs
│   └── milestones.csv              # Internship milestone records
├── modules/
│   ├── __init__.py
│   ├── data_manager.py             # CSV persistence, validation, CRUD, demo generator
│   ├── progress_tracker.py         # Completion rate, KPIs, and at-risk detection
│   ├── analytics.py                # Aggregations, rankings, deadlines, weekly/monthly metrics
│   ├── visualizations.py           # Plotly interactive & Matplotlib downloadable charts
│   └── report_generator.py         # ReportLab PDFs, OpenPyXL Excel, and CSV exports
├── reports/                        # Saved PDF and Excel report outputs
├── screenshots/                    # Dashboard and chart screenshots
└── tests/
    ├── test_core.py                # Data, analytics, visual, and report unit tests
    └── test_app_smoke.py           # Streamlit AppTest multi-page smoke test
```

---

## Installation Instructions

1. **Clone or download the repository** and navigate into the project directory:
   ```bash
   cd AI-Internship-Progress-Tracker
   ```

2. **(Recommended) Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows PowerShell:
   .venv\Scripts\Activate.ps1
   # macOS / Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run the Application

Launch the Streamlit dashboard from inside `AI-Internship-Progress-Tracker/`:

```bash
streamlit run app.py
```

The application will automatically verify or initialize the CSV datasets in `data/` and open at `http://localhost:8501`.

To run the automated test suite:

```bash
pytest tests -v
```

---

## Screenshots

Generated high-resolution dashboard analytics previews are stored in `screenshots/`:

- `screenshots/task_status_pie.png` — Task status distribution across workflow stages
- `screenshots/student_performance_bar.png` — Cohort completion rate and evaluation score comparison
- `screenshots/weekly_progress_line.png` — Weekly task completions and cumulative progress trend
- `screenshots/difficulty_comparison.png` — Task completion breakdown by difficulty level

*(You can also capture live browser screenshots of the Streamlit UI and place them in `screenshots/` for final submission.)*

---

## Future Enhancements

- Role-based authentication for mentors, coordinators, and interns.
- Automated email/Slack reminders for tasks entering the `Due Soon` or `Overdue` window.
- GitHub / LMS webhook integration to auto-log task submissions.
- Optional SQLite/PostgreSQL backend adapter behind the existing `DataManager` interface for larger cohorts.
