"""Streamlit AppTest smoke verification across all navigation pages."""

from __future__ import annotations

import sys
from pathlib import Path

from streamlit.testing.v1 import AppTest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def test_all_pages_render_without_exception() -> None:
    at = AppTest.from_file(str(PROJECT_ROOT / "app.py"), default_timeout=20)
    at.run()
    assert not at.exception

    pages = [
        "Overview Dashboard",
        "Student Management",
        "Task Management",
        "Progress & Milestones",
        "Analytics & At-Risk",
        "Reports & Data Export",
    ]
    for page_name in pages:
        at.sidebar.radio(key="nav_page").set_value(page_name).run()
        assert not at.exception, f"Page '{page_name}' raised an exception: {at.exception}"
