"""VeriGuard AI – TruthEngine

Evidence-Based AI Verification Platform.
Tagline: "Verify Before You Trust."

Run with:
    python -m streamlit run app.py --server.port 8501
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from ui import (
    analytics,
    dashboard,
    evidence,
    history,
    review,
    settings,
    upload,
    verify,
)
from ui.components import (
    APP_NAME,
    init_session_state,
    inject_global_css,
    render_footer,
    render_sidebar,
)

_FAVICON_PATH = Path(__file__).resolve().parent / "assets" / "favicon.png"

# Must be the first Streamlit command executed on every run.
st.set_page_config(
    page_title=APP_NAME,
    page_icon=str(_FAVICON_PATH) if _FAVICON_PATH.exists() else "VG",
    layout="wide",
    initial_sidebar_state="expanded",
)

PAGE_ROUTER = {
    "Dashboard": dashboard.render,
    "Document Library": upload.render,
    "Verify Claims": verify.render,
    "Evidence Explorer": evidence.render,
    "Review Center": review.render,
    "Verification History": history.render,
    "Analytics": analytics.render,
    "Settings": settings.render,
}


def main() -> None:
    """Initialize state, apply design system CSS, render sidebar, and route active page."""
    init_session_state()
    inject_global_css()

    active_page = render_sidebar()
    page_fn = PAGE_ROUTER.get(active_page, dashboard.render)
    page_fn()
    render_footer()


if __name__ == "__main__":
    main()
