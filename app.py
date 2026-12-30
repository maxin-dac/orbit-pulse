"""Streamlit entry point: page configuration, navigation and shared layout."""

from __future__ import annotations

import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app import components as ui
from app.data import load_meta, load_version
from app.i18n import APP_NAME, current_lang, freshness_text, t
from app.pages import calendar, missions, overview, stats, vehicles

LINKEDIN_URL = "https://www.linkedin.com/in/maximendacleu"
GITHUB_URL = "https://github.com/maxin-dac"

st.set_page_config(
    page_title=APP_NAME,
    page_icon=str(ROOT / "assets" / "favicon.png"),
    layout="wide",
    initial_sidebar_state="auto",
)

if "ui_mode" not in st.session_state:
    st.session_state.ui_mode = (
        "dark" if st.query_params.get("theme") == "dark" else "light"
    )

ui.inject_css()
lang = current_lang()
pages = [
    st.Page(overview.render, title=t(lang, "nav_short_overview"),
            icon=":material/space_dashboard:", url_path="overview"),
    st.Page(calendar.render, title=t(lang, "nav_short_calendar"),
            icon=":material/calendar_month:", url_path="calendar"),
    st.Page(missions.render, title=t(lang, "nav_short_missions"),
            icon=":material/satellite_alt:", url_path="missions"),
    st.Page(stats.render, title=t(lang, "nav_short_stats"),
            icon=":material/public:", url_path="statistics"),
    st.Page(vehicles.render, title=t(lang, "nav_short_vehicles"),
            icon=":material/rocket_launch:", url_path="vehicles"),
]
navigation = st.navigation(pages, position="hidden")

ui.sidebar_brand(APP_NAME, t(lang, "tagline"))
ui.side_section(t(lang, "side_nav"))
for page in pages:
    st.sidebar.page_link(page, width="stretch")
lang = ui.sidebar_settings()
if st.query_params.get("theme") != st.session_state.ui_mode:
    st.query_params["theme"] = st.session_state.ui_mode

meta = load_meta()
ui.sidebar_footer(
    LINKEDIN_URL,
    GITHUB_URL,
    f"{t(lang, 'version_label')} {load_version()}",
    freshness_text(meta, lang),
    t(lang, "freshness_missing"),
)
ui.render_header(freshness_text(meta, lang), t(lang, "freshness_missing"))

navigation.run()
