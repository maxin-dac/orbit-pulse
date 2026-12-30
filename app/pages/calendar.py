"""Launch calendar: upcoming schedule and recent results with mission details."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app import components as ui
from app import exports
from app.data import description_for, load_launches, utc_now, with_launch_costs
from app.i18n import (
    countdown_short,
    country_label,
    current_lang,
    fmt_datetime,
    fmt_musd,
    orbit_label,
    provider_type_label,
    status_label,
    t,
)


def _cost_text(row, lang: str) -> str:
    value = row.get("cost_musd")
    if value is None or value != value:
        return t(lang, "veh_cost_missing")
    return fmt_musd(value, lang)


def _search_mask(rows: pd.DataFrame, query: str) -> pd.Series:
    needle = query.casefold()
    columns = ["name", "rocket", "provider", "site", "mission"]
    return rows.apply(
        lambda row: needle in " ".join(str(row[col]) for col in columns).casefold(),
        axis=1,
    )


def render() -> None:
    lang = current_lang()
    frame = with_launch_costs(load_launches())
    ui.page_heading(t(lang, "cal_title"), t(lang, "cal_subtitle"))
    if frame.empty:
        st.info(t(lang, "data_missing"))
        return

    now = utc_now()
    col_period, col_search, col_provider = st.columns([1.3, 2.0, 1.6])
    with col_period:
        period = st.pills(
            t(lang, "cal_period"),
            ["upcoming", "previous"],
            key="cal_period",
            default="upcoming",
            format_func=lambda code: t(
                lang, "cal_tab_upcoming" if code == "upcoming" else "cal_tab_previous"
            ),
        )
    with col_search:
        query = st.text_input(
            t(lang, "cal_search"), placeholder=t(lang, "cal_search_ph")
        )
    with col_provider:
        providers = sorted(frame["provider"].dropna().unique())
        provider_filter = st.selectbox(
            t(lang, "cal_provider"),
            [""] + providers,
            format_func=lambda value: t(lang, "cal_all") if value == "" else value,
        )

    is_upcoming = period != "previous"
    rows = frame[frame["net_dt"] >= now] if is_upcoming else frame[frame["net_dt"] < now]
    rows = rows.sort_values("net_dt", ascending=is_upcoming).reset_index(drop=True)
    if query:
        rows = rows[_search_mask(rows, query)]
    if provider_filter:
        rows = rows[rows["provider"] == provider_filter]
    if rows.empty:
        st.info(t(lang, "cal_no_rows"))
        return

    display = pd.DataFrame(
        {
            t(lang, "col_date"): rows["net_dt"].map(lambda value: fmt_datetime(value, lang)),
        }
    )
    if is_upcoming:
        display[t(lang, "col_countdown")] = rows["net_dt"].map(
            lambda value: countdown_short((value - now).total_seconds(), lang)
        )
    else:
        display[t(lang, "col_status")] = rows["status_abbrev"].map(
            lambda abbrev: status_label(abbrev, lang)
        )
    display[t(lang, "col_name")] = rows["name"]
    display[t(lang, "col_rocket")] = rows["rocket"]
    display[t(lang, "col_provider")] = rows["provider"]
    display[t(lang, "col_site")] = rows["site"]
    display[t(lang, "col_cost")] = rows.apply(
        lambda row: _cost_text(row, lang), axis=1
    )

    column_config = {
        t(lang, "col_date"): st.column_config.Column(width=112),
        t(lang, "col_countdown"): st.column_config.Column(width=118),
        t(lang, "col_status"): st.column_config.Column(width=88),
        t(lang, "col_name"): st.column_config.Column(width=176),
        t(lang, "col_rocket"): st.column_config.Column(width=118),
        t(lang, "col_provider"): st.column_config.Column(width=120),
        t(lang, "col_site"): st.column_config.Column(width=118),
        t(lang, "col_cost"): st.column_config.Column(width=172),
    }
    st.caption(t(lang, "cal_hint"))
    st.dataframe(
        display,
        key="cal_table",
        on_select="rerun",
        selection_mode="single-row",
        hide_index=True,
        width="stretch",
        height=430,
        column_config=column_config,
    )

    state = st.session_state.get("cal_table")
    selected = state.selection.rows if state and state.selection else []
    if selected:
        launch = rows.iloc[selected[0]]
        with st.container(border=True):
            ui.section_title(t(lang, "cal_detail"))
            left, right = st.columns([1.2, 1])
            with left:
                chips = ui.status_chip(
                    launch["status_abbrev"], status_label(launch["status_abbrev"], lang)
                ) + " " + ui.orbit_badge(launch["orbit"], orbit_label(launch["orbit"], lang))
                st.markdown(chips, unsafe_allow_html=True)
                ui.fact_rows(
                    [
                        (t(lang, "col_rocket"), launch["rocket"]),
                        (t(lang, "cal_family"), launch["rocket_family"]),
                        (t(lang, "cal_manufacturer"), launch["manufacturer"]),
                        (t(lang, "col_provider"), launch["provider"]),
                        (t(lang, "cal_provider_type"), provider_type_label(launch["provider_type"], lang)),
                        (t(lang, "cal_pad"), launch["pad"]),
                        (t(lang, "cal_country"), country_label(launch["pad_country"], lang)),
                        (t(lang, "cal_designator"), launch["designator"]),
                        *ui.cost_pairs(launch, lang),
                    ],
                    missing_label=t(lang, "not_provided"),
                )
                ui.cost_source_link(launch, lang)
            with right:
                st.markdown(f"**{t(lang, 'cal_objective')}**")
                st.caption(f"{fmt_datetime(launch['net_dt'], lang)} UTC")
                description = description_for(launch, lang)
                if description:
                    st.markdown(description)
                else:
                    st.caption(t(lang, "cal_no_description"))
                if launch["net_dt"] >= now:
                    ics = exports.ics_content(launch, description)
                    if ics:
                        st.download_button(
                            t(lang, "add_to_calendar"),
                            data=ics,
                            file_name=exports.ics_file_name(launch["name"]),
                            mime="text/calendar",
                            key="cal_ics",
                        )
