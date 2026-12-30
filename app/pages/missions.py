"""Mission explorer: objectives and payloads of recent and upcoming flights."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app import components as ui
from app import exports
from app.data import description_for, load_launches, utc_now, with_launch_costs
from app.i18n import (
    country_label,
    current_lang,
    fmt_date,
    fmt_datetime,
    mission_type_label,
    orbit_label,
    provider_type_label,
    status_label,
    t,
)

DISPLAY_LIMIT = 100


def _detail_panel(rows: pd.DataFrame, lang: str) -> None:
    """Searchable mission sheet with direct link sharing and calendar export."""
    now = utc_now()
    ids = rows["id"].tolist()
    requested = st.query_params.get("mission", "")
    if requested in ids:
        default_index = ids.index(requested)
    else:
        planned = rows[rows["net_dt"] >= now]
        default_index = ids.index(planned.iloc[0]["id"]) if not planned.empty else 0
    labels = {
        row["id"]: f"{row['name']} · {fmt_date(row['net_dt'], lang)}"
        for _, row in rows.iterrows()
    }
    selected = st.selectbox(
        t(lang, "ms_open"),
        ids,
        index=default_index,
        format_func=lambda value: labels.get(value, ""),
        key="ms_mission",
    )
    if st.query_params.get("mission", "") != selected:
        st.query_params["mission"] = selected
    mission = rows[rows["id"] == selected].iloc[0]

    with st.container(border=True):
        ui.section_title(t(lang, "ms_detail"))
        chips = ui.status_chip(
            mission["status_abbrev"], status_label(mission["status_abbrev"], lang)
        ) + " " + ui.orbit_badge(
            mission["orbit"], orbit_label(mission["orbit"], lang)
        )
        st.markdown(chips, unsafe_allow_html=True)
        left, right = st.columns([1.2, 1])
        with left:
            ui.fact_rows(
                [
                    (t(lang, "col_name"), mission["name"]),
                    (t(lang, "ms_col_mission"), mission["mission"]),
                    (t(lang, "col_date"), f"{fmt_datetime(mission['net_dt'], lang)} UTC"),
                    (t(lang, "col_rocket"), mission["rocket"]),
                    (t(lang, "cal_family"), mission["rocket_family"]),
                    (t(lang, "cal_manufacturer"), mission["manufacturer"]),
                    (t(lang, "col_provider"), mission["provider"]),
                    (t(lang, "cal_provider_type"),
                     provider_type_label(mission["provider_type"], lang)),
                    (t(lang, "cal_pad"), mission["pad"]),
                    (t(lang, "cal_country"),
                     country_label(mission["pad_country"], lang)),
                    (t(lang, "cal_designator"), mission["designator"]),
                    *ui.cost_pairs(mission, lang),
                ],
                missing_label=t(lang, "not_provided"),
            )
            ui.cost_source_link(mission, lang)
        with right:
            st.markdown(f"**{t(lang, 'cal_objective')}**")
            description = description_for(mission, lang)
            if description:
                st.markdown(description)
            else:
                st.caption(t(lang, "cal_no_description"))
            if mission["net_dt"] >= now:
                ics = exports.ics_content(mission, description)
                if ics:
                    action_export, action_share = st.columns(2, gap="small")
                    with action_export:
                        st.download_button(
                            t(lang, "add_to_calendar"),
                            data=ics,
                            file_name=exports.ics_file_name(mission["name"]),
                            mime="text/calendar",
                            width="stretch",
                            key="ms_ics",
                        )
                    with action_share:
                        ui.copy_link_button(
                            exports.share_url(selected),
                            selected,
                            t(lang, "share_link"),
                            t(lang, "link_copied"),
                        )


def render() -> None:
    lang = current_lang()
    frame = with_launch_costs(load_launches())
    ui.page_heading(t(lang, "ms_title"), t(lang, "ms_subtitle"))
    if frame.empty:
        st.info(t(lang, "data_missing"))
        return

    col_search, col_type, col_orbit = st.columns([2.2, 1.6, 1.6])
    with col_search:
        query = st.text_input(
            t(lang, "ms_search"), placeholder=t(lang, "ms_search_ph")
        )
    with col_type:
        types = st.multiselect(
            t(lang, "ms_type"),
            sorted(frame["mission_type"].dropna().unique()),
            format_func=lambda value: mission_type_label(value, lang),
            placeholder=t(lang, "ms_all"),
        )
    with col_orbit:
        orbits = sorted(frame["orbit"].dropna().unique())
        orbit_filter = st.selectbox(
            t(lang, "ms_orbit"),
            [""] + orbits,
            format_func=lambda value: t(lang, "ms_all") if value == "" else orbit_label(value, lang),
        )

    rows = frame
    if query:
        needle = query.casefold()
        rows = rows[
            rows.apply(
                lambda row: needle
                in f"{row['mission']} {row['mission_description']} {row['orbit']}".casefold(),
                axis=1,
            )
        ]
    if types:
        rows = rows[rows["mission_type"].isin(types)]
    if orbit_filter:
        rows = rows[rows["orbit"] == orbit_filter]
    now = utc_now()
    recent = rows[rows["net_dt"] < now].sort_values("net_dt", ascending=False)
    planned = rows[rows["net_dt"] >= now].sort_values("net_dt")
    rows = pd.concat([recent, planned])

    if rows.empty:
        st.info(t(lang, "ms_empty"))
        return

    head_caption, head_export = st.columns([3, 1], gap="small")
    with head_caption:
        st.caption(t(lang, "ms_count", count=len(rows.head(DISPLAY_LIMIT))))
    with head_export:
        st.download_button(
            t(lang, "ms_export"),
            data=exports.missions_csv(rows, lang),
            file_name="missions.csv",
            mime="text/csv",
            width="stretch",
            key="ms_csv",
        )
    if len(rows) > DISPLAY_LIMIT:
        st.caption(t(lang, "ms_limit", count=DISPLAY_LIMIT))

    _detail_panel(rows, lang)

    for _, row in rows.head(DISPLAY_LIMIT).iterrows():
        title = row["mission"] or row["name"]
        label = f"{title} · {fmt_date(row['net_dt'], lang)}"
        with st.expander(label):
            chips = ui.status_chip(
                row["status_abbrev"], status_label(row["status_abbrev"], lang)
            ) + " " + ui.orbit_badge(row["orbit"], orbit_label(row["orbit"], lang))
            st.markdown(chips, unsafe_allow_html=True)
            description = description_for(row, lang)
            if description:
                st.markdown(description)
            ui.fact_rows(
                [
                    (t(lang, "col_name"), row["name"]),
                    (t(lang, "col_date"), f"{fmt_datetime(row['net_dt'], lang)} UTC"),
                    (t(lang, "col_rocket"), row["rocket"]),
                    (t(lang, "col_provider"), row["provider"]),
                    (t(lang, "col_site"), row["site"]),
                    (t(lang, "cal_type"), mission_type_label(row["mission_type"], lang)),
                    *ui.cost_pairs(row, lang, compact=True),
                ],
                missing_label=t(lang, "not_provided"),
            )
