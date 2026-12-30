"""Visual identity shared by every page: light and dark palettes."""

from __future__ import annotations

from dataclasses import dataclass, field

import streamlit as st

FONT_STACK = '"Segoe UI", "Segoe UI Variable Text", "Noto Sans", system-ui, -apple-system, sans-serif'
PLOTLY_FONT = "Segoe UI, Noto Sans, system-ui, sans-serif"


@dataclass(frozen=True)
class Palette:
    """Every color used by the interface, charts and HTML components."""

    name: str
    page: str
    card: str
    border: str
    ink: str
    graphite: str
    slate: str
    mist: str
    blue: str
    blue_deep: str
    blue_soft: str
    blue_pale: str
    blue_tint: str
    grid: str
    hero_end: str
    tag_bg: str
    scrollbar: str
    pie_text: str
    banner_bg: str
    banner_text: str
    banner_sub: str
    map_land: str
    map_water: str
    cadence_low: str
    cadence_mid: str
    cadence_high: str
    series: tuple = ()
    map_scale_low: str = "#B9CDFB"
    map_scale_high: str = "#1D4ED8"
    status_colors: dict = field(default_factory=dict)

    @property
    def is_dark(self) -> bool:
        return self.name == "dark"


LIGHT = Palette(
    name="light",
    page="#F2F3F5",
    card="#FFFFFF",
    border="#E3E6EB",
    ink="#16191F",
    graphite="#3F4650",
    slate="#6B7280",
    mist="#9AA1AC",
    blue="#2563EB",
    blue_deep="#1D4ED8",
    blue_soft="#6D93F5",
    blue_pale="#B9CDFB",
    blue_tint="#EFF4FF",
    grid="#E8EAEE",
    hero_end="#F7F9FD",
    tag_bg="#EEF1F5",
    scrollbar="#D6DAE0",
    pie_text="#FFFFFF",
    banner_bg="#16191F",
    banner_text="#FFFFFF",
    banner_sub="#C7CCD4",
    map_land="#EDEFF3",
    map_water="#FFFFFF",
    cadence_low="#C4CAD3",
    cadence_mid="#6B7280",
    cadence_high="#16191F",
    series=("#16191F", "#1D4ED8", "#5B84F0", "#8FAEF7", "#B9CDFB"),
    map_scale_low="#B9CDFB",
    map_scale_high="#1D4ED8",
    status_colors={
        "Success": "#16191F",
        "Deployed": "#16191F",
        "Failure": "#6B7280",
        "Partial Failure": "#9AA1AC",
        "In Flight": "#3F4650",
        "Go": "#3F4650",
        "Countdown": "#3F4650",
        "TBD": "#C4CAD3",
        "TBC": "#C4CAD3",
        "Hold": "#9AA1AC",
        "On Hold": "#9AA1AC",
    },
)

DARK = Palette(
    name="dark",
    page="#0B1220",
    card="#111A2C",
    border="#22304A",
    ink="#E8EDF7",
    graphite="#C6CFDE",
    slate="#94A2B8",
    mist="#67778F",
    blue="#6D93F5",
    blue_deep="#8FAEF7",
    blue_soft="#5B84F0",
    blue_pale="#AFC5F9",
    blue_tint="#1C2B47",
    grid="#1D2B44",
    hero_end="#16233B",
    tag_bg="#1B2A44",
    scrollbar="#2C3D5C",
    pie_text="#0B1220",
    banner_bg="#1B2A44",
    banner_text="#E8EDF7",
    banner_sub="#9FB0C8",
    map_land="#1B2A44",
    map_water="#0E1728",
    cadence_low="#3A4A66",
    cadence_mid="#7488A9",
    cadence_high="#E8EDF7",
    series=("#E8EDF7", "#AFC5F9", "#7DA2F2", "#5B84F0", "#3E63C4"),
    map_scale_low="#31497B",
    map_scale_high="#AFC5F9",
    status_colors={
        "Success": "#E8EDF7",
        "Deployed": "#E8EDF7",
        "Failure": "#94A2B8",
        "Partial Failure": "#67778F",
        "In Flight": "#C6CFDE",
        "Go": "#C6CFDE",
        "Countdown": "#C6CFDE",
        "TBD": "#46536B",
        "TBC": "#46536B",
        "Hold": "#67778F",
        "On Hold": "#67778F",
    },
)

PALETTES = {"light": LIGHT, "dark": DARK}


def active_mode() -> str:
    """Active display mode: session state first, then the theme query parameter."""
    mode = st.session_state.get("ui_mode")
    if mode is None:
        mode = "dark" if st.query_params.get("theme") == "dark" else "light"
    return mode if mode in PALETTES else "light"


def get_palette() -> Palette:
    return PALETTES[active_mode()]


def status_color(abbrev: str, palette: Palette | None = None) -> str:
    palette = palette or get_palette()
    return palette.status_colors.get(abbrev, palette.mist)


def build_css(palette: Palette | None = None) -> str:
    palette = palette or get_palette()
    base = f"""
html, body, div:not([data-testid="stIconMaterial"]), span:not([data-testid="stIconMaterial"]), p, label, input, button,
[class*="st-emotion"]:not([data-testid="stIconMaterial"]) {{
    font-family: {FONT_STACK} !important;
}}
[data-testid="stIconMaterial"] {{
    display: none;
}}
.stApp {{
    background-color: {palette.page};
    color: {palette.graphite};
}}
#MainMenu, footer, [data-testid="stHeaderAction"], [data-testid="stAppDeployButton"] {{
    visibility: hidden;
}}
[data-testid="stHeader"], [data-testid="stAppViewContainer"], .stAppViewBlock {{
    background-color: transparent;
}}
section[data-testid="stSidebar"] {{
    background-color: {palette.card};
    border-right: 1px solid {palette.border};
}}
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {{
    color: {palette.slate};
}}
[data-testid="stSidebarNav"] a, [data-testid="stSidebarNav"] button {{
    color: {palette.slate};
    border-radius: 8px;
}}
[data-testid="stSidebarNav"] a:hover, [data-testid="stSidebarNav"] button:hover {{
    background-color: {palette.page};
    color: {palette.ink};
}}
[data-testid="stSidebarNav"] a[aria-current="page"], [data-testid="stSidebarNav"] button[aria-current="page"] {{
    color: {palette.blue};
    background-color: {palette.blue_tint};
}}
[data-testid="stWidgetLabel"] p {{
    color: {palette.slate};
    font-size: 13px;
}}
[data-testid="stSelectbox"] button[aria-haspopup="listbox"] {{
    background-color: transparent;
    color: {palette.slate};
}}
.stButton > button {{
    background-color: transparent;
    color: {palette.blue};
    border: 1px solid {palette.border};
    border-radius: 8px;
}}
.stButton > button:hover {{
    background-color: {palette.blue};
    color: {palette.card};
    border-color: {palette.blue};
}}
[data-testid="stDownloadButton"] > button {{
    background-color: transparent;
    color: {palette.blue};
    border: 1px solid {palette.border};
    border-radius: 8px;
}}
[data-testid="stDownloadButton"] > button:hover {{
    background-color: {palette.blue};
    color: {palette.card};
    border-color: {palette.blue};
}}
[data-testid="stDownloadButton"] > button:focus:not(:active) {{
    background-color: transparent;
    color: {palette.blue};
    border-color: {palette.border};
}}
[data-testid="stExpander"] summary::before {{
    content: "";
    display: inline-block;
    width: 7px;
    height: 7px;
    border-right: 1.5px solid {palette.graphite};
    border-bottom: 1.5px solid {palette.graphite};
    transform: rotate(-45deg);
    margin: 0 10px 3px 2px;
    transition: transform 0.15s ease;
}}
[data-testid="stExpander"] details[open] summary::before {{
    transform: rotate(45deg);
    border-color: {palette.blue};
    margin-bottom: 0;
}}
[data-testid="stExpander"] {{
    background-color: {palette.card};
    border: 1px solid {palette.card};
    border-radius: 10px;
    overflow: hidden;
}}
[data-testid="stExpander"] summary {{
    color: {palette.ink};
    padding: 8px 14px;
}}
[data-testid="stExpander"] summary:hover {{
    color: {palette.blue};
}}
[data-testid="stExpander"] summary {{
    font-size: 14px;
}}
[data-testid="stVerticalBlockBorderWrapper"] {{
    background-color: {palette.card};
    border: 1px solid {palette.card};
    border-radius: 12px;
}}
[data-testid="stDataFrame"] {{
    background-color: {palette.card};
    border: 1px solid {palette.card};
    border-radius: 10px;
}}
[data-testid="stPageLink"] {{
    color: {palette.slate};
    border-radius: 8px;
}}
[data-testid="stPageLink"]:hover {{
    color: {palette.blue};
    background-color: {palette.blue_tint};
}}
section[data-testid="stSidebar"] [data-testid="stColumn"] {{
    min-width: 0;
}}
section[data-testid="stSidebar"] [data-testid="stPageLink"] {{
    padding: 6px 10px;
    font-size: 14px;
    margin-bottom: 2px;
}}
section[data-testid="stSidebar"] [data-testid="stPageLink"] [data-testid="stIconMaterial"] {{
    display: inline-flex;
    color: {palette.slate};
}}
section[data-testid="stSidebar"] [data-testid="stPageLink"].nav-active,
section[data-testid="stSidebar"] [data-testid="stPageLink"].nav-active a,
section[data-testid="stSidebar"] [data-testid="stPageLink"].nav-active a span {{
    color: {palette.blue} !important;
}}
section[data-testid="stSidebar"] [data-testid="stPageLink"].nav-active {{
    background-color: {palette.blue_tint};
    font-weight: 600;
}}
.side-divider {{
    border-top: 1px solid {palette.border};
    margin: 14px 0 2px 0;
}}
.side-section {{
    color: {palette.mist};
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1.6px;
    text-transform: uppercase;
    margin: 6px 0 6px 0;
}}
.side-caption {{
    color: {palette.slate};
    font-size: 11px;
    font-weight: 600;
    padding-top: 8px;
}}
div[data-rac][role="radiogroup"][data-orientation="horizontal"] {{
    background-color: {palette.tag_bg};
    border: 1px solid {palette.border};
    border-radius: 999px;
    padding: 3px;
    gap: 2px;
}}
div[data-rac][role="radiogroup"][data-orientation="horizontal"] button[role="radio"] {{
    background-color: transparent !important;
    border: none;
    border-radius: 999px;
    min-height: 26px;
    padding: 2px 12px;
}}
div[data-rac][role="radiogroup"][data-orientation="horizontal"] button[role="radio"]:hover p,
div[data-rac][role="radiogroup"][data-orientation="horizontal"] button[role="radio"]:hover span {{
    color: {palette.ink};
}}
div[data-rac][role="radiogroup"][data-orientation="horizontal"] button[role="radio"] p,
div[data-rac][role="radiogroup"][data-orientation="horizontal"] button[role="radio"] span {{
    color: {palette.slate};
    font-size: 12.5px;
}}
div[data-rac][role="radiogroup"][data-orientation="horizontal"]
button[role="radio"][aria-checked="true"] {{
    background-color: {palette.card} !important;
    box-shadow: 0 1px 4px rgba(0, 0, 0, 0.25);
}}
div[data-rac][role="radiogroup"][data-orientation="horizontal"]
button[role="radio"][aria-checked="true"] p,
div[data-rac][role="radiogroup"][data-orientation="horizontal"]
button[role="radio"][aria-checked="true"] span {{
    color: {palette.ink};
    font-weight: 600;
}}
[data-testid="stLayoutWrapper"] > [data-testid="stVerticalBlock"] {{
    background-color: {palette.card};
    border: 1px solid {palette.card};
    border-radius: 12px;
    margin-bottom: 14px;
}}
[data-testid="stSidebarCollapseButton"] button,
[data-testid="stExpandSidebarButton"],
[data-testid="stExpandSidebarButton"] button {{
    opacity: 1;
    visibility: visible !important;
    position: relative;
    width: 28px;
    height: 28px;
    background: transparent;
}}
[data-testid="stSidebarCollapseButton"] button::before,
[data-testid="stSidebarCollapseButton"] button::after,
[data-testid="stExpandSidebarButton"]::before,
[data-testid="stExpandSidebarButton"]::after,
[data-testid="stExpandSidebarButton"] button::before,
[data-testid="stExpandSidebarButton"] button::after {{
    content: "";
    position: absolute;
    top: 11px;
    width: 7px;
    height: 7px;
}}
[data-testid="stSidebarCollapseButton"] button::before,
[data-testid="stSidebarCollapseButton"] button::after {{
    border-left: 2px solid {palette.ink};
    border-bottom: 2px solid {palette.ink};
    transform: rotate(45deg);
}}
[data-testid="stSidebarCollapseButton"] button::before {{
    left: 9px;
}}
[data-testid="stSidebarCollapseButton"] button::after {{
    left: 15px;
}}
[data-testid="stExpandSidebarButton"]::before,
[data-testid="stExpandSidebarButton"] button::before {{
    left: 7px;
}}
[data-testid="stExpandSidebarButton"]::after,
[data-testid="stExpandSidebarButton"] button::after {{
    left: 13px;
}}
[data-testid="stExpandSidebarButton"]::before,
[data-testid="stExpandSidebarButton"]::after,
[data-testid="stExpandSidebarButton"] button::before,
[data-testid="stExpandSidebarButton"] button::after {{
    border-right: 2px solid {palette.ink};
    border-bottom: 2px solid {palette.ink};
    transform: rotate(-45deg);
}}
[data-testid="stSidebarCollapseButton"] button:hover::before,
[data-testid="stSidebarCollapseButton"] button:hover::after,
[data-testid="stExpandSidebarButton"]:hover::before,
[data-testid="stExpandSidebarButton"]:hover::after {{
    border-color: {palette.blue};
}}
[data-testid="stHorizontalBlock"] {{
    flex-wrap: wrap;
    row-gap: 12px;
}}
[data-testid="stColumn"] {{
    min-width: min(100%, 200px);
}}
.social-link {{
    color: {palette.slate};
    display: inline-flex;
}}
.social-link:hover {{
    color: {palette.ink};
}}
[data-testid="stAlert"] {{
    background-color: {palette.blue_tint};
    color: {palette.graphite};
}}
.stApp a {{
    color: {palette.blue};
}}
.stApp a:hover {{
    color: {palette.blue_pale if palette.is_dark else palette.blue_deep};
}}
.stApp a.social-link {{
    color: {palette.slate};
    display: inline-flex;
}}
.stApp a.social-link:hover {{
    color: {palette.ink};
}}
.timeline {{
    display: flex;
    flex-direction: column;
}}
.timeline-item {{
    display: flex;
    align-items: flex-start;
    gap: 14px;
    padding: 9px 2px;
}}
.timeline-item + .timeline-item {{
    border-top: 1px solid {palette.border};
}}
.tl-badge {{
    flex: 0 0 84px;
    text-align: right;
    color: {palette.slate};
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
    line-height: 1.6;
}}
.timeline-item:first-child .tl-badge {{
    color: {palette.blue};
}}
.tl-rail {{
    position: relative;
    flex: 0 0 12px;
    align-self: stretch;
}}
.tl-rail::before {{
    content: "";
    position: absolute;
    top: -10px;
    bottom: -10px;
    left: calc(50% - 1px);
    width: 2px;
    background-color: {palette.border};
}}
.timeline-item:first-child .tl-rail::before {{
    top: 5px;
}}
.timeline-item:last-child .tl-rail::before {{
    bottom: auto;
    height: 16px;
}}
.tl-dot {{
    position: relative;
    z-index: 1;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background-color: {palette.card};
    border: 2px solid {palette.mist};
    box-sizing: border-box;
    margin: 4px auto 0 auto;
}}
.timeline-item:first-child .tl-dot {{
    background-color: {palette.blue};
    border-color: {palette.blue};
}}
.tl-body {{
    flex: 1;
    min-width: 0;
}}
.tl-title {{
    color: {palette.ink};
    font-size: 13px;
    line-height: 1.45;
}}
.tl-title a {{
    color: {palette.ink};
    text-decoration: none;
}}
.tl-title a:hover {{
    color: {palette.blue};
}}
.tl-sub {{
    color: {palette.slate};
    font-size: 12px;
    margin-top: 1px;
}}
.day-banner {{
    display: flex;
    align-items: center;
    gap: 14px;
    background-color: {palette.banner_bg};
    border-radius: 12px;
    padding: 12px 18px;
    margin-bottom: 14px;
}}
.day-banner svg {{
    flex: 0 0 auto;
}}
.day-title {{
    color: {palette.banner_text};
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 0.2px;
}}
.day-sub {{
    color: {palette.banner_sub};
    font-size: 12px;
    margin-top: 2px;
}}
hr {{
    background-color: {palette.border};
}}
::-webkit-scrollbar {{
    width: 9px;
    height: 9px;
}}
::-webkit-scrollbar-track {{
    background: transparent;
}}
::-webkit-scrollbar-thumb {{
    background-color: {palette.scrollbar};
    border-radius: 5px;
}}
"""
    if palette.is_dark:
        base += _dark_extras(palette)
    return base


def _dark_extras(palette: Palette) -> str:
    """Dark only overrides: painted canvas widgets, pills and native chrome."""
    return f"""
[data-testid="stHeader"] {{
    background-color: transparent;
}}
[data-testid="stDataFrame"] canvas {{
    filter: invert(0.93) hue-rotate(180deg);
}}
[data-testid="stElementToolbarButtonContainer"] {{
    background-color: {palette.tag_bg} !important;
    border: 1px solid {palette.border};
    border-radius: 8px;
}}
[data-testid="stElementToolbarButtonContainer"] button {{
    background-color: transparent !important;
}}
[data-testid="stElementToolbarButtonContainer"] svg {{
    color: {palette.slate};
    fill: {palette.slate};
}}
[data-testid="stSelectbox"] [role="group"],
[data-testid="stTextInputRootElement"],
[data-testid="stMultiSelect"] [role="group"] {{
    background-color: {palette.card};
    border: 1px solid {palette.border};
    border-radius: 8px;
}}
[data-testid="stSelectbox"] input,
[data-testid="stTextInputField"],
[data-testid="stMultiSelect"] input {{
    background-color: transparent;
    color: {palette.ink};
}}
[data-testid="stSelectbox"] input::placeholder,
[data-testid="stTextInputField"]::placeholder,
[data-testid="stMultiSelect"] input::placeholder {{
    color: {palette.mist};
}}
[data-testid="stMultiSelectTagsContainer"] span {{
    background-color: {palette.tag_bg} !important;
    color: {palette.graphite} !important;
    border: 1px solid {palette.border};
}}
[data-testid="stMultiSelectTagsContainer"] {{
    background-color: transparent;
}}
[data-testid="stMultiSelectDropdown"] {{
    background-color: {palette.card};
    border: 1px solid {palette.border};
    border-radius: 8px;
    overflow: hidden;
}}
[data-testid="stMultiSelectDropdown"] li {{
    background-color: {palette.card};
    color: {palette.ink};
}}
[data-testid="stMultiSelectDropdown"] li:hover {{
    background-color: {palette.page};
}}
[data-testid="stSelectbox"] button[aria-haspopup="listbox"] {{
    background-color: transparent;
    color: {palette.slate};
}}
[data-testid="stSelectbox"] button[aria-haspopup="listbox"]:hover {{
    color: {palette.blue};
}}
[data-rac][role="listbox"] {{
    background-color: {palette.card};
    border: 1px solid {palette.border};
    border-radius: 8px;
}}
[data-rac][role="listbox"] [role="option"] {{
    background-color: {palette.card};
    color: {palette.ink};
}}
[data-rac][role="listbox"] [role="option"]:hover,
[data-rac][role="listbox"] [role="option"][data-focused="true"] {{
    background-color: {palette.page};
}}
"""


def chart_layout(fig, height: int = 340, showlegend: bool = False,
                 palette: Palette | None = None) -> None:
    palette = palette or get_palette()
    fig.update_layout(
        height=height,
        paper_bgcolor=palette.card,
        plot_bgcolor=palette.card,
        font={"family": PLOTLY_FONT, "color": palette.slate, "size": 12},
        margin={"l": 4, "r": 4, "t": 4, "b": 4},
        showlegend=showlegend,
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "left",
            "x": 0,
            "font": {"size": 11, "color": palette.slate},
        },
        hoverlabel={
            "bgcolor": palette.card,
            "bordercolor": palette.border,
            "font": {"color": palette.ink, "size": 12},
        },
    )
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        linecolor=palette.border,
        tickfont={"size": 11, "color": palette.slate},
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=palette.grid,
        gridwidth=1,
        zeroline=False,
        linecolor=palette.border,
        tickfont={"size": 11, "color": palette.slate},
    )
