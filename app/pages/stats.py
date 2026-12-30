"""Sites & providers page: cadence, providers and geography of recent activity."""

from __future__ import annotations

import streamlit as st

from app import charts
from app import components as ui
from app.data import (
    active_sites,
    distinct_providers,
    load_launches,
    previous,
    site_profile,
    success_rate,
    utc_now,
)
from app.i18n import (
    country_label,
    countdown_short,
    current_lang,
    fmt_date,
    fmt_int,
    fmt_pct,
    status_label,
    t,
)
from app.theme import get_palette

WINDOW_DAYS = {6: 182, 12: 365, 24: 730}


def render() -> None:
    lang = current_lang()
    frame = load_launches()
    ui.page_heading(t(lang, "st_title"), t(lang, "st_subtitle"))
    if frame.empty:
        st.info(t(lang, "data_missing"))
        return

    months = st.pills(
        t(lang, "st_window"),
        [6, 12, 24],
        key="st_window",
        default=12,
        format_func=lambda value: t(lang, {6: "st_w6", 12: "st_w12", 24: "st_w24"}[value]),
    )
    past = previous(frame, within_days=WINDOW_DAYS[months])
    if past.empty:
        st.info(t(lang, "st_empty"))
        return

    sites = active_sites(past)
    ui.kpi_cards(
        [
            {"label": t(lang, "st_kpi_total"), "value": fmt_int(len(past), lang)},
            {"label": t(lang, "st_kpi_success"), "value": fmt_pct(success_rate(past), lang)},
            {
                "label": t(lang, "st_kpi_providers"),
                "value": fmt_int(distinct_providers(past), lang),
            },
            {"label": t(lang, "st_kpi_sites"), "value": fmt_int(len(sites), lang)},
        ]
    )

    left, right = st.columns(2, gap="medium")
    with left, st.container(border=True):
        ui.section_title(t(lang, "st_cadence"))
        st.plotly_chart(
            charts.cadence_figure(past, lang, height=330),
            width="stretch",
            config={"displayModeBar": False},
        )
    with right, st.container(border=True):
        ui.section_title(t(lang, "st_providers"))
        st.plotly_chart(
            charts.providers_figure(past, lang),
            width="stretch",
            config={"displayModeBar": False},
        )

    left, right = st.columns(2, gap="medium")
    with left, st.container(border=True):
        ui.section_title(t(lang, "st_countries"))
        st.plotly_chart(
            charts.countries_figure(past, lang),
            width="stretch",
            config={"displayModeBar": False},
        )
    with right, st.container(border=True):
        ui.section_title(t(lang, "st_status"))
        st.plotly_chart(
            charts.status_figure(past, lang, height=330),
            width="stretch",
            config={"displayModeBar": False},
        )

    with st.container(border=True):
        ui.section_title(t(lang, "st_map"))
        st.caption(t(lang, "st_map_sub"))
        site_options = [""] + sites["site"].tolist()
        site_filter = st.selectbox(
            t(lang, "st_site_pick"),
            site_options,
            format_func=lambda value: t(lang, "st_site_all")
            if value == ""
            else value,
            key="st_site",
        )
        focus = None
        if site_filter:
            site_row = sites[sites["site"] == site_filter].iloc[0]
            focus = {
                "name": site_filter,
                "lat": float(site_row["latitude"]),
                "lon": float(site_row["longitude"]),
            }
        st.plotly_chart(
            charts.sites_map(sites, lang, focus=focus),
            width="stretch",
            config={"displayModeBar": False, "scrollZoom": True},
        )
        if focus:
            profile = site_profile(past, frame, site_filter)
            st.markdown(
                f'<div style="border-top:1px solid {get_palette().border};margin:14px 0 4px 0;"></div>',
                unsafe_allow_html=True,
            )
            left, right = st.columns([1, 1.2], gap="medium")
            with left:
                ui.fact_rows(
                    [
                        (t(lang, "cal_country"),
                         country_label(profile["country"], lang)),
                        (t(lang, "st_kpi_total"), fmt_int(profile["launches"], lang)),
                        (t(lang, "st_site_share"), fmt_pct(profile["share"], lang)),
                        (t(lang, "st_kpi_success"),
                         fmt_pct(profile["success_rate"], lang)),
                        (t(lang, "st_site_upcoming"),
                         fmt_int(profile["upcoming_count"], lang)),
                        (t(lang, "st_site_rockets"),
                         " · ".join(profile["rockets"])),
                        (t(lang, "st_providers"),
                         " · ".join(profile["providers"])),
                    ],
                    missing_label=t(lang, "not_provided"),
                )
            with right:
                if not profile["upcoming"].empty:
                    ui.section_title(t(lang, "st_site_next"))
                    ui.mini_list(
                        [
                            (
                                row["name"],
                                f"{fmt_date(row['net_dt'], lang)} · "
                                f"{countdown_short((row['net_dt'] - utc_now()).total_seconds(), lang)}",
                            )
                            for _, row in profile["upcoming"].iterrows()
                        ]
                    )
                if not profile["recent"].empty:
                    ui.section_title(t(lang, "st_site_recent"))
                    ui.mini_list(
                        [
                            (
                                row["name"],
                                f"{fmt_date(row['net_dt'], lang)} · "
                                f"{status_label(row['status_abbrev'], lang)}",
                            )
                            for _, row in profile["recent"].iterrows()
                        ]
                    )

    with st.container(border=True):
        ui.section_title(t(lang, "st_sites"))
        table = sites.head(12)[["site", "pad_country", "launches"]].rename(
            columns={
                "site": t(lang, "col_site"),
                "pad_country": t(lang, "cal_country"),
                "launches": t(lang, "st_launches"),
            }
        )
        table[t(lang, "cal_country")] = table[t(lang, "cal_country")].map(
            lambda value: country_label(value, lang)
        )
        st.dataframe(
            table,
            hide_index=True,
            width="stretch",
            column_config={
                t(lang, "col_site"): st.column_config.Column(width="large"),
                t(lang, "cal_country"): st.column_config.Column(width="medium"),
                t(lang, "st_launches"): st.column_config.Column(width="small"),
            },
        )
