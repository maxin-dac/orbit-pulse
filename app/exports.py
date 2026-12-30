"""Export helpers: calendar files, CSV downloads and shareable links."""

from __future__ import annotations

import re
from datetime import datetime, timezone

import pandas as pd
import streamlit as st

from app.i18n import (
    APP_NAME,
    country_label,
    fmt_datetime,
    fmt_musd,
    mission_type_label,
    orbit_label,
    status_label,
    t,
)

ICS_MAX_LINE = 72


def _cost_cell(row, lang: str) -> str:
    value = row.get("cost_musd")
    if value is None or value != value:
        return t(lang, "veh_cost_missing")
    return fmt_musd(value, lang)


def _ics_escape(value) -> str:
    text = str(value).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,")
    return text.replace("\r\n", "\\n").replace("\n", "\\n")


def _fold(line: str) -> list[str]:
    parts = []
    while len(line) > ICS_MAX_LINE:
        parts.append(line[:ICS_MAX_LINE])
        line = " " + line[ICS_MAX_LINE:]
    parts.append(line)
    return parts


def ics_file_name(name: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9 _-]+", "-", str(name)).strip("- ")
    return (clean or "launch")[:60] + ".ics"


def ics_content(row, description: str = "") -> str | None:
    """Build a VCALENDAR event for one launch, all day when the date is TBD."""
    start = row.get("net_dt")
    if start is None or pd.isna(start):
        return None
    end = pd.to_datetime(row.get("window_end"), errors="coerce", utc=True)
    if pd.isna(end) or end <= start or end > start + pd.Timedelta(days=1):
        end = start + pd.Timedelta(hours=1)
    all_day = (
        (start.hour, start.minute, start.second) == (0, 0, 0)
        and str(row.get("status_abbrev") or "") in ("TBD", "TBC")
    )
    if all_day:
        dt_start = "DTSTART;VALUE=DATE:" + start.strftime("%Y%m%d")
        dt_end = "DTEND;VALUE=DATE:" + (start + pd.Timedelta(days=1)).strftime("%Y%m%d")
    else:
        dt_start = "DTSTART:" + start.strftime("%Y%m%dT%H%M%SZ")
        dt_end = "DTEND:" + end.strftime("%Y%m%dT%H%M%SZ")
    location_parts = [str(row.get("site") or ""), str(row.get("pad") or "")]
    location = _ics_escape(", ".join(part for part in location_parts if part))
    lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//" + APP_NAME + "//Launch tracking//FR",
        "CALSCALE:GREGORIAN",
        "BEGIN:VEVENT",
        "UID:" + _ics_escape(row.get("id") or "") + "@orbitpulse",
        "DTSTAMP:" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"),
        dt_start,
        dt_end,
        "SUMMARY:" + _ics_escape(row.get("name") or row.get("mission") or ""),
    ]
    if location:
        lines.append("LOCATION:" + location)
    if description:
        lines.append("DESCRIPTION:" + _ics_escape(description))
    lines.extend(["END:VEVENT", "END:VCALENDAR"])
    folded = []
    for line in lines:
        folded.extend(_fold(line))
    return "\r\n".join(folded) + "\r\n"


def missions_csv(rows: pd.DataFrame, lang: str) -> bytes:
    """Localized CSV of the filtered mission list, ready for spreadsheets."""
    frame = pd.DataFrame(
        {
            t(lang, "col_date"): rows["net_dt"].map(
                lambda value: fmt_datetime(value, lang) + " UTC"
            ),
            t(lang, "col_name"): rows["name"],
            t(lang, "ms_col_mission"): rows["mission"],
            t(lang, "col_rocket"): rows["rocket"],
            t(lang, "cal_family"): rows["rocket_family"],
            t(lang, "col_provider"): rows["provider"],
            t(lang, "col_site"): rows["site"],
            t(lang, "cal_country"): rows["pad_country"].map(
                lambda value: country_label(value, lang)
            ),
            t(lang, "ms_orbit"): rows["orbit"].map(lambda value: orbit_label(value, lang)),
            t(lang, "cal_type"): rows["mission_type"].map(
                lambda value: mission_type_label(value, lang)
            ),
            t(lang, "col_status"): rows["status_abbrev"].map(
                lambda value: status_label(value, lang)
            ),
            t(lang, "col_cost"): rows.apply(lambda row: _cost_cell(row, lang), axis=1),
        }
    )
    return frame.to_csv(index=False).encode("utf-8-sig")


def share_url(mission_id: str) -> str:
    """Fallback shareable URL, built from the host serving the application."""
    host = ""
    try:
        host = st.context.headers.get("Host") or ""
    except Exception:
        host = ""
    if not host:
        return f"/missions?mission={mission_id}"
    scheme = "https"
    if host.startswith("localhost") or host.startswith("127.0.0.1") or ":" in host:
        scheme = "http"
    return f"{scheme}://{host}/missions?mission={mission_id}"
