"""Reusable layout primitives rendered with custom HTML."""

from __future__ import annotations

import html
import json

import streamlit as st

from app.i18n import APP_NAME, cost_basis_label, fmt_musd, source_label, t
from app.theme import get_palette


def _logo(pal) -> str:
    return (
        '<svg width="30" height="30" viewBox="0 0 48 48" fill="none" '
        'xmlns="http://www.w3.org/2000/svg">'
        f'<ellipse cx="24" cy="24" rx="20" ry="8.5" transform="rotate(-28 24 24)" '
        f'stroke="{pal.ink}" stroke-width="1.8" opacity="0.75"/>'
        f'<circle cx="24" cy="24" r="4.6" fill="{pal.ink}"/>'
        f'<circle cx="41.8" cy="17.8" r="2.8" fill="{pal.blue}"/>'
        "</svg>"
    )


_NAV_SCRIPT = """
<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>html,body{margin:0;height:0;overflow:hidden;}</style></head>
<body><script>
(function () {
    var w = window.parent;
    if (w.__orbitPulseNavTimer) { return; }
    function mark() {
        var path = w.location.pathname.replace(/\\/+$/, "") || "/";
        var links = w.document.querySelectorAll(
            'section[data-testid="stSidebar"] [data-testid="stPageLink-NavLink"]'
        );
        for (var i = 0; i < links.length; i++) {
            var anchor = links[i];
            var href = (anchor.getAttribute("href") || "").replace(/\\/+$/, "");
            var candidates = href === "" ? ["/", "/overview"] : ["/" + href];
            var wrap = anchor.closest('[data-testid="stPageLink"]');
            if (!wrap) { continue; }
            wrap.classList.toggle("nav-active", candidates.indexOf(path) !== -1);
        }
    }
    mark();
    w.__orbitPulseNavTimer = w.setInterval(mark, 700);
})();
</script></body></html>
"""


def inject_css() -> None:
    from app.theme import build_css

    st.markdown(f"<style>{build_css()}</style>", unsafe_allow_html=True)
    st.iframe(
        _NAV_SCRIPT,
        height=1,
        tab_index=-1,
        alt="Sidebar navigation highlight",
    )


def escape_html(value) -> str:
    return html.escape(str(value), quote=False)


def sidebar_brand(app_name: str, tagline: str) -> None:
    """Top of the sidebar: logo, product name and localized tagline."""
    pal = get_palette()
    st.sidebar.markdown(
        f'<div style="display:flex;align-items:flex-start;gap:10px;padding:4px 2px 0 2px;">'
        f"{_logo(pal)}"
        f"<div>"
        f'<div style="color:{pal.ink};font-size:17px;font-weight:700;'
        f'letter-spacing:0.2px;line-height:1.2;">{escape_html(app_name)}</div>'
        f'<div style="color:{pal.slate};font-size:11.5px;margin-top:3px;line-height:1.35;">'
        f"{escape_html(tagline)}</div>"
        "</div></div>",
        unsafe_allow_html=True,
    )


def side_section(text: str) -> None:
    """Small uppercase caption introducing a sidebar group."""
    st.sidebar.markdown(
        f'<div class="side-section">{escape_html(text)}</div>',
        unsafe_allow_html=True,
    )


def sidebar_settings() -> str:
    """Language and theme switches on one row each, styled alike in both modes."""
    if "lang" not in st.session_state:
        st.session_state.lang = "fr"
    lang_key = st.session_state.lang
    st.sidebar.markdown('<div class="side-divider"></div>', unsafe_allow_html=True)
    side_section(t(lang_key, "side_prefs"))
    lang_col, lang_switch = st.sidebar.columns([1, 1.75], gap="small")
    with lang_col:
        st.markdown(
            f'<div class="side-caption">{escape_html(t(lang_key, "lang_label"))}</div>',
            unsafe_allow_html=True,
        )
    with lang_switch:
        st.pills(
            t(lang_key, "lang_label"),
            ["fr", "en"],
            key="lang",
            label_visibility="collapsed",
            format_func=lambda code: "FR" if code == "fr" else "EN",
        )
    theme_col, theme_switch = st.sidebar.columns([1, 1.75], gap="small")
    with theme_col:
        st.markdown(
            f'<div class="side-caption">{escape_html(t(lang_key, "theme_label"))}</div>',
            unsafe_allow_html=True,
        )
    with theme_switch:
        st.pills(
            t(lang_key, "theme_label"),
            ["light", "dark"],
            key="ui_mode",
            label_visibility="collapsed",
            format_func=lambda mode: t(
                lang_key, "theme_light" if mode == "light" else "theme_dark"
            ),
        )
    return st.session_state.lang


def sidebar_footer(linkedin_url: str, github_url: str, version_text: str,
                   freshness: str | None, missing_label: str) -> None:
    """Bottom of the sidebar: social links, version and dataset freshness."""
    pal = get_palette()
    data_line = freshness or missing_label
    icons = f"""
<div style="display:flex;gap:14px;padding:0 2px 4px 2px;">
    <a class="social-link" href="{linkedin_url}" target="_blank" rel="noopener"
       title="LinkedIn" aria-label="LinkedIn">
        <svg width="19" height="19" viewBox="0 0 24 24" fill="currentColor">
            <path d="M20.447 20.452h-3.554v-5.569c0-1.328-.027-3.037-1.852-3.037-1.853 0-2.136 1.445-2.136 2.939v5.667H9.351V9h3.414v1.561h.046c.477-.9 1.637-1.85 3.37-1.85 3.601 0 4.267 2.37 4.267 5.455v6.286zM5.337 7.433c-1.144 0-2.063-.926-2.063-2.065 0-1.138.92-2.063 2.063-2.063 1.14 0 2.064.925 2.064 2.063 0 1.139-.925 2.065-2.064 2.065zm1.782 13.019H3.555V9h3.564v11.452zM22.225 0H1.771C.792 0 0 .774 0 1.729v20.542C0 23.227.792 24 1.771 24h20.451C23.2 24 24 23.227 24 22.271V1.729C24 .774 23.2 0 22.225 0z"/>
        </svg>
    </a>
    <a class="social-link" href="{github_url}" target="_blank" rel="noopener"
       title="GitHub" aria-label="GitHub">
        <svg width="19" height="19" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12"/>
        </svg>
    </a>
</div>
"""
    st.sidebar.markdown(
        f'<div class="side-divider"></div>{icons}'
        f'<div style="color:{pal.mist};font-size:11px;line-height:1.5;padding:0 2px 10px 2px;">'
        f"{escape_html(version_text)}<br>{escape_html(data_line)}</div>",
        unsafe_allow_html=True,
    )


def render_header(freshness: str | None, missing_label: str) -> None:
    """Slim top bar over the main area: brand mark and dataset freshness."""
    pal = get_palette()
    badge_text = freshness or missing_label
    badge_color = pal.slate if freshness else pal.mist
    st.markdown(
        f'<div style="display:flex;align-items:center;gap:14px;flex-wrap:wrap;row-gap:8px;padding:4px 2px 10px 2px;'
        f'border-bottom:1px solid {pal.border};margin-bottom:16px;">'
        f'<div style="flex:1;display:flex;align-items:center;gap:12px;">'
        f"{_logo(pal)}"
        f'<div style="color:{pal.ink};font-size:20px;font-weight:600;letter-spacing:0.3px;">'
        f"{APP_NAME}</div>"
        "</div>"
        f'<div style="color:{badge_color};font-size:12px;border:1px solid {pal.border};'
        f"background-color:{pal.card};padding:6px 12px;border-radius:999px;white-space:nowrap;"
        f'">{badge_text}</div>'
        "</div>",
        unsafe_allow_html=True,
    )


def day_banner(title: str, subtitle: str) -> None:
    """Dark strip announcing an imminent lift off."""
    pal = get_palette()
    rocket = (
        '<svg width="26" height="26" viewBox="0 0 24 24" fill="none">'
        '<path d="M12 2.5c2.3 1.9 3.6 4.7 3.6 7.6 0 1.8-.4 3.4-1.1 4.8h-5c-.7-1.4-1.1-3-1.1-4.8'
        ' 0-2.9 1.3-5.7 3.6-7.6z" '
        f'stroke="{pal.blue_pale}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<circle cx="12" cy="9.4" r="1.5" fill="{pal.blue_pale}"/>'
        '<path d="M8.4 13.4 6 16.6l2.9.5" '
        f'stroke="{pal.blue_pale}" stroke-width="1.5" stroke-linejoin="round"/>'
        '<path d="M15.6 13.4l2.4 3.2-2.9.5" '
        f'stroke="{pal.blue_pale}" stroke-width="1.5" stroke-linejoin="round"/>'
        '<path d="M10.6 17.1 12 21.5l1.4-4.4" '
        f'stroke="{pal.blue_pale}" stroke-width="1.5" stroke-linejoin="round"/>'
        "</svg>"
    )
    st.markdown(
        f'<div class="day-banner">{rocket}<div>'
        f'<div class="day-title">{escape_html(title)}</div>'
        f'<div class="day-sub">{escape_html(subtitle)}</div>'
        "</div></div>",
        unsafe_allow_html=True,
    )


def page_heading(title: str, subtitle: str) -> None:
    pal = get_palette()
    st.markdown(
        f'<div style="margin:2px 0 14px 0;">'
        f'<div style="color:{pal.ink};font-size:24px;font-weight:600;">{title}</div>'
        f'<div style="color:{pal.slate};font-size:13px;margin-top:2px;">{subtitle}</div>'
        "</div>",
        unsafe_allow_html=True,
    )


def section_title(text: str) -> None:
    pal = get_palette()
    st.markdown(
        f'<div style="color:{pal.slate};font-size:12px;font-weight:600;'
        f"letter-spacing:1.4px;text-transform:uppercase;margin:2px 0 8px 0;\">{text}</div>",
        unsafe_allow_html=True,
    )


def kpi_cards(items: list[dict]) -> None:
    pal = get_palette()
    columns = st.columns(len(items), gap="medium")
    for column, item in zip(columns, items):
        value = str(item["value"])
        size = 30 if len(value) <= 9 else 16
        with column:
            st.markdown(
                f'<div style="background-color:{pal.card};border-radius:12px;padding:14px 16px;'
                f'min-height:96px;box-sizing:border-box;margin-bottom:16px;">'
                f'<div style="color:{pal.slate};font-size:11px;letter-spacing:1.2px;'
                f'text-transform:uppercase;min-height:28px;line-height:1.25;">{item["label"]}</div>'
                f'<div style="color:{item.get("color", pal.ink)};font-size:{size}px;'
                f'font-weight:600;line-height:1.2;margin-top:4px;">{value}</div>'
                f'<div style="color:{pal.mist};font-size:12px;margin-top:4px;min-height:16px;'
                f'">{item.get("sub", "")}</div>'
                "</div>",
                unsafe_allow_html=True,
            )


def mission_timeline(items: list[dict]) -> None:
    """Vertical rail of the next planned launches, linked to their mission sheet."""
    parts = []
    for item in items:
        parts.append(
            '<div class="timeline-item">'
            f'<div class="tl-badge">{escape_html(item["badge"])}</div>'
            '<div class="tl-rail"><div class="tl-dot"></div></div>'
            '<div class="tl-body">'
            f'<div class="tl-title"><a href="{escape_html(item["href"])}">'
            f'{escape_html(item["name"])}</a>'
            f' <span class="tl-sub">· {escape_html(item["provider"])}</span></div>'
            f'<div class="tl-sub">{escape_html(item["meta"])}</div>'
            "</div></div>"
        )
    st.markdown(f'<div class="timeline">{"".join(parts)}</div>', unsafe_allow_html=True)


def mini_list(pairs: list[tuple[str, str]]) -> None:
    """Compact two column rows used inside detail panels."""
    pal = get_palette()
    rows = "".join(
        f'<div style="display:flex;justify-content:space-between;gap:12px;'
        f'padding:6px 0;border-bottom:1px solid {pal.border};">'
        f'<span style="color:{pal.ink};font-size:12px;min-width:0;">{escape_html(name)}</span>'
        f'<span style="color:{pal.slate};font-size:12px;white-space:nowrap;">{escape_html(meta)}</span>'
        "</div>"
        for name, meta in pairs
    )
    st.markdown(rows, unsafe_allow_html=True)


def launch_rows(items: list[dict]) -> None:
    """Compact launch rows with a name, a date line and a status chip."""
    pal = get_palette()
    rows = "".join(
        f'<div style="display:flex;align-items:center;justify-content:space-between;gap:12px;'
        f'padding:7px 0;border-bottom:1px solid {pal.border};">'
        f'<div style="min-width:0;">'
        f'<div style="color:{pal.ink};font-size:12px;line-height:1.35;">{escape_html(item["name"])}</div>'
        f'<div style="color:{pal.slate};font-size:11px;margin-top:1px;">{escape_html(item["meta"])}</div>'
        "</div>"
        f'<div style="flex:0 0 auto;">{item["chip"]}</div>'
        "</div>"
        for item in items
    )
    st.markdown(rows, unsafe_allow_html=True)


def status_chip(abbrev: str, label: str) -> str:
    pal = get_palette()
    return (
        f'<span style="display:inline-block;padding:2px 10px;border-radius:999px;'
        f"border:1px solid {pal.blue};color:{pal.blue};font-size:11px;letter-spacing:0.6px;"
        f'background-color:{pal.blue_tint};">{escape_html(label)}</span>'
    )


def orbit_badge(orbit: str, label: str | None = None) -> str:
    pal = get_palette()
    if not orbit:
        return ""
    text = label if label is not None else orbit
    return (
        f'<span style="display:inline-block;padding:2px 10px;border-radius:999px;'
        f"border:1px solid {pal.blue};color:{pal.blue};font-size:11px;"
        f'letter-spacing:0.6px;background-color:{pal.blue_tint};">{escape_html(text)}</span>'
    )


def fact_rows(pairs: list[tuple[str, str]], missing_label: str = "") -> None:
    pal = get_palette()

    def display(value) -> str:
        text = str(value).strip()
        if value is None or value != value or text in ("", "nan", "None", "<NA>"):
            return escape_html(missing_label)
        return escape_html(text)

    rows = "".join(
        f'<div style="display:flex;padding:7px 0;border-bottom:1px solid {pal.border};">'
        f'<div style="width:42%;color:{pal.slate};font-size:12px;padding-right:8px;'
        f'box-sizing:border-box;">{escape_html(label)}</div>'
        f'<div style="flex:1;color:{pal.ink};font-size:12px;">{display(value)}</div>'
        "</div>"
        for label, value in pairs
    )
    st.markdown(rows, unsafe_allow_html=True)


def cost_pairs(row, lang: str, compact: bool = False) -> list[tuple[str, str]]:
    """Reference cost rows for one launch, with an explicit missing label."""
    cost = row.get("cost_musd")
    if cost is None or cost != cost:
        return [(t(lang, "veh_cost_block"), t(lang, "veh_cost_missing"))]
    pairs = [(t(lang, "veh_cost_block"), fmt_musd(cost, lang))]
    basis = cost_basis_label(row.get("cost_basis", ""), lang)
    as_of = str(row.get("cost_as_of") or "").strip()
    if basis:
        pairs.append(
            (t(lang, "veh_cost_basis"), f"{basis} · {as_of}" if as_of else basis)
        )
    if compact:
        return pairs
    source = source_label(row.get("cost_source", ""), lang)
    if source:
        pairs.append((t(lang, "veh_cost_source"), source))
    note_key = "cost_note_fr" if lang == "fr" else "cost_note_en"
    note = row.get(note_key)
    if note is not None and note == note and str(note).strip() not in ("", "nan", "None"):
        pairs.append((t(lang, "veh_col_note"), str(note)))
    return pairs


def cost_source_link(row, lang: str) -> None:
    """Link to the public source of the reference cost, when available."""
    url = str(row.get("cost_source_url") or "").strip()
    if not url:
        return
    st.markdown(
        f'<div style="padding-top:8px;"><a href="{escape_html(url)}" target="_blank" '
        f'rel="noopener" style="font-size:12px;">'
        f'{escape_html(t(lang, "veh_cost_source_link"))}</a></div>',
        unsafe_allow_html=True,
    )


def countdown_frame(target_ms: int, label: str, date_text: str, units: dict,
                    remind: dict | None = None, notify: dict | None = None) -> None:
    """Live countdown with seconds, optional browser reminder for lift off."""
    pal = get_palette()
    units_json = json.dumps(units)
    remind_json = json.dumps(remind or {})
    notify_json = json.dumps(notify or {})
    reminder_html = ""
    if remind:
        reminder_html = (
            '<div class="remind" id="remindRow">'
            '<button id="remindBtn" type="button" onclick="armReminder()">'
            '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" '
            'stroke="currentColor" stroke-width="2" stroke-linecap="round" '
            'stroke-linejoin="round"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/>'
            '<path d="M13.7 21a2 2 0 0 1-3.4 0"/></svg>'
            f"<span>{escape_html(remind['label'])}</span>"
            '</button><span class="state" id="remindState"></span>'
            "</div>"
        )
    document = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
html, body {{ margin: 0; padding: 0; height: 100%; background: transparent; }}
body, div, span {{
    font-family: "Segoe UI", "Segoe UI Variable Text", "Noto Sans", system-ui, sans-serif;
}}
.card {{
    height: 100%;
    box-sizing: border-box;
    border-radius: 14px;
    background: linear-gradient(145deg, {pal.card} 0%, {pal.hero_end} 100%);
    padding: 14px 18px;
    text-align: right;
}}
.label {{
    color: {pal.slate};
    font-size: 11px;
    letter-spacing: 1.2px;
    text-transform: uppercase;
}}
.digits {{
    font-size: 26px;
    font-weight: 200;
    line-height: 1.25;
    margin-top: 2px;
    background: linear-gradient(90deg, {pal.blue_deep} 0%, {pal.blue_soft} 100%);
    -webkit-background-clip: text;
    background-clip: text;
    color: transparent;
    -webkit-text-fill-color: transparent;
    white-space: nowrap;
}}
.date {{ color: {pal.slate}; font-size: 12px; margin-top: 2px; }}
.remind {{
    display: flex;
    justify-content: flex-end;
    align-items: center;
    gap: 10px;
    margin-top: 7px;
    min-height: 18px;
}}
.remind button {{
    background: none;
    border: none;
    color: {pal.blue};
    font-size: 11.5px;
    font-family: "Segoe UI", "Segoe UI Variable Text", "Noto Sans", system-ui, sans-serif;
    display: inline-flex;
    align-items: center;
    gap: 6px;
    cursor: pointer;
    padding: 0;
}}
.remind button:hover {{ text-decoration: underline; }}
.remind .state {{ color: {pal.slate}; font-size: 11px; }}
</style>
</head>
<body>
<div class="card">
    <div class="label">{escape_html(label)}</div>
    <div class="digits" id="cd">0</div>
    <div class="date">{escape_html(date_text)}</div>
    {reminder_html}
</div>
<script>
const target = {int(target_ms)};
const units = {units_json};
const remind = {remind_json};
const notify = {notify_json};
let armed = false;
let fired = false;
function pad(value) {{ return String(value).padStart(2, "0"); }}
function setState(text) {{
    document.getElementById("remindState").textContent = text;
}}
function armReminder() {{
    if (armed) {{ return; }}
    if (!("Notification" in window)) {{ setState(remind.unsupported); return; }}
    Notification.requestPermission().then(function (permission) {{
        if (permission !== "granted") {{ setState(remind.denied); return; }}
        armed = true;
        setState(remind.armed);
    }}).catch(function () {{ setState(remind.denied); }});
}}
function render() {{
    const diff = Math.max(0, Math.floor((target - Date.now()) / 1000));
    const days = Math.floor(diff / 86400);
    const hours = Math.floor((diff % 86400) / 3600);
    const minutes = Math.floor((diff % 3600) / 60);
    const seconds = diff % 60;
    let text = days > 0 ? days + units.day : "";
    text += hours + units.hour + pad(minutes) + units.minute + pad(seconds) + units.second;
    document.getElementById("cd").textContent = text;
    const row = document.getElementById("remindRow");
    if (row) {{ row.style.display = diff <= 0 ? "none" : "flex"; }}
    if (armed && !fired && diff > 0 && diff <= 600) {{
        fired = true;
        try {{ new Notification(notify.title, {{ body: notify.body }}); }} catch (err) {{}}
        setState(remind.sent);
    }}
}}
render();
setInterval(render, 1000);
</script>
</body>
</html>
"""
    st.iframe(document, height=142, alt=f"{label} · {date_text}")


def hero_next_launch(name: str, context: str, chip_html: str, label: str,
                     target_ms: int, date_text: str, units: dict,
                     countdown_label: str, remind: dict | None = None,
                     notify: dict | None = None) -> None:
    pal = get_palette()
    left, right = st.columns([2.55, 1.45], gap="small")
    with left:
        st.markdown(
                f'<div style="background:linear-gradient(145deg, {pal.card} 0%, {pal.hero_end} 100%);'
            f"border-radius:14px;padding:16px 20px;"
            f'min-height:142px;box-sizing:border-box;margin-bottom:14px;">'
            f'<div style="color:{pal.slate};font-size:11px;letter-spacing:1.4px;'
            f'text-transform:uppercase;">{escape_html(label)}</div>'
            f'<div style="color:{pal.ink};font-size:21px;font-weight:600;margin-top:4px;'
            f'line-height:1.25;">{escape_html(name)}</div>'
            f'<div style="color:{pal.slate};font-size:13px;margin-top:5px;">{escape_html(context)}</div>'
            f'<div style="margin-top:8px;">{chip_html}</div>'
            "</div>",
            unsafe_allow_html=True,
        )
    with right:
        countdown_frame(target_ms, countdown_label, date_text, units, remind, notify)


def copy_link_button(fallback_url: str, mission_id: str, label: str,
                     copied_label: str) -> None:
    """Copy the current mission URL to the clipboard, styled like app buttons."""
    pal = get_palette()
    fallback_json = json.dumps(fallback_url)
    mission_json = json.dumps(mission_id)
    copied_json = json.dumps(copied_label)
    document = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
html, body {{ margin: 0; padding: 0; background: transparent; }}
body, button, div, span {{
    font-family: "Segoe UI", "Segoe UI Variable Text", "Noto Sans", system-ui, sans-serif;
}}
button {{
    display: block;
    width: 100%;
    min-height: 38px;
    box-sizing: border-box;
    background-color: transparent;
    color: {pal.blue};
    border: 1px solid {pal.border};
    border-radius: 8px;
    font-size: 14px;
    padding: 4px 16px;
    text-align: center;
    cursor: pointer;
}}
button:hover {{
    background-color: {pal.blue};
    border-color: {pal.blue};
    color: {pal.card};
}}
button:disabled {{
    cursor: default;
}}
.url {{
    display: none;
    margin-top: 8px;
    color: {pal.slate};
    font-size: 11px;
    word-break: break-all;
}}
</style>
</head>
<body>
<button id="copyBtn" type="button">{escape_html(label)}</button>
<div class="url" id="copyOut"></div>
<script>
const fallback = {fallback_json};
const missionId = {mission_json};
const copied = {copied_json};
function targetUrl() {{
    try {{
        const url = new URL(window.parent.location.href);
        url.search = "";
        url.searchParams.set("mission", missionId);
        return url.toString();
    }} catch (err) {{
        return fallback;
    }}
}}
document.getElementById("copyBtn").addEventListener("click", function () {{
    const url = targetUrl();
    const button = document.getElementById("copyBtn");
    const out = document.getElementById("copyOut");
    if (!navigator.clipboard || !navigator.clipboard.writeText) {{
        out.textContent = url;
        out.style.display = "block";
        return;
    }}
    navigator.clipboard.writeText(url).then(
        function () {{
            button.textContent = copied;
            button.disabled = true;
        }},
        function () {{
            out.textContent = url;
            out.style.display = "block";
        }}
    );
}});
</script>
</body>
</html>
"""
    st.iframe(document, height=42, alt=label)


def sidebar_version(text: str) -> None:
    pal = get_palette()
    st.sidebar.markdown(
        f'<div style="padding:8px 2px 2px 2px;color:{pal.mist};font-size:11px;">'
        f"{escape_html(text)}</div>",
        unsafe_allow_html=True,
    )
