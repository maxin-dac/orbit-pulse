"""Overview page: next launch, key indicators and recent cadence."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app import charts
from app import components as ui
from app.data import (
    distinct_providers,
    load_launches,
    next_launch,
    previous,
    success_rate,
    upcoming,
    utc_now,
)
from app.i18n import (
    countdown_short,
    countdown_units,
    current_lang,
    fmt_datetime,
    fmt_int,
    fmt_pct,
    status_label,
    t,
)


def _timeline(frame: pd.DataFrame, lang: str, count: int = 6) -> None:
    now = utc_now()
    items = []
    for _, row in upcoming(frame).head(count).iterrows():
        items.append(
            {
                "badge": countdown_short((row["net_dt"] - now).total_seconds(), lang),
                "name": row["name"],
                "href": f"/missions?mission={row['id']}",
                "provider": row["provider"],
                "meta": f"{fmt_datetime(row['net_dt'], lang)} UTC · {row['site']}",
            }
        )
    ui.mission_timeline(items)


def render() -> None:
    lang = current_lang()
    frame = load_launches()
    ui.page_heading(t(lang, "ov_title"), t(lang, "ov_intro"))
    if frame.empty:
        st.info(t(lang, "data_missing"))
        return

    nxt = next_launch(frame)
    if nxt is not None:
        hours_left = (nxt["net_dt"] - utc_now()).total_seconds() / 3600
        if hours_left < 1:
            banner_title = t(lang, "ov_day_1")
        elif hours_left < 24:
            banner_title = t(lang, "ov_day_24")
        else:
            banner_title = ""
        if banner_title:
            time_part = f"{nxt['net_dt'].hour:02d}:{nxt['net_dt'].minute:02d}"
            ui.day_banner(
                banner_title,
                t(lang, "ov_day_sub", time=time_part, site=nxt["site"]),
            )
        context = " · ".join(
            str(part) for part in (nxt["rocket"], nxt["provider"], nxt["site"]) if part
        )
        ui.hero_next_launch(
            name=nxt["name"],
            context=context,
            chip_html=ui.status_chip(
                nxt["status_abbrev"], status_label(nxt["status_abbrev"], lang)
            ),
            label=t(lang, "ov_next"),
            target_ms=int(nxt["net_dt"].timestamp() * 1000),
            date_text=f"{fmt_datetime(nxt['net_dt'], lang)} UTC",
            units=countdown_units(lang),
            countdown_label=t(lang, "ov_countdown"),
            remind={
                "label": t(lang, "cd_remind"),
                "armed": t(lang, "cd_remind_armed"),
                "denied": t(lang, "cd_remind_denied"),
                "unsupported": t(lang, "cd_remind_unsupported"),
                "sent": t(lang, "cd_remind_sent"),
            },
            notify={
                "title": t(lang, "cd_notify_title"),
                "body": t(lang, "cd_notify_body", name=nxt["name"]),
            },
        )
    else:
        st.info(t(lang, "ov_no_upcoming"))

    past_year = previous(frame, 365)
    future_180 = upcoming(frame, 180)
    providers_frame = pd.concat([past_year, upcoming(frame)])
    ui.kpi_cards(
        [
            {"label": t(lang, "ov_kpi_launches"), "value": fmt_int(len(past_year), lang)},
            {"label": t(lang, "ov_kpi_success"), "value": fmt_pct(success_rate(past_year), lang)},
            {
                "label": t(lang, "ov_kpi_providers"),
                "value": fmt_int(distinct_providers(providers_frame), lang),
            },
            {
                "label": t(lang, "ov_kpi_upcoming"),
                "value": fmt_int(len(future_180), lang),
                "sub": t(lang, "ov_kpi_upcoming_sub"),
            },
        ]
    )

    left, right = st.columns(2, gap="medium")
    with left, st.container(border=True):
        ui.section_title(t(lang, "ov_cadence"))
        st.caption(t(lang, "ov_cadence_sub"))
        st.plotly_chart(
            charts.cadence_figure(past_year, lang),
            width="stretch",
            config={"displayModeBar": False},
        )
    with right, st.container(border=True):
        ui.section_title(t(lang, "ov_status"))
        st.caption(t(lang, "ov_status_sub"))
        st.plotly_chart(
            charts.status_figure(past_year, lang),
            width="stretch",
            config={"displayModeBar": False},
        )

    ui.section_title(t(lang, "ov_list"))
    st.caption(t(lang, "ov_list_more", count=fmt_int(len(upcoming(frame)), lang)))
    _timeline(frame, lang)
