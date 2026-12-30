"""Rockets page: fleet activity, reliability and indicative per-flight costs."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from app import charts
from app import components as ui
from app.data import (
    completed,
    cost_overview,
    load_launches,
    previous,
    success_rate,
    utc_now,
    vehicle_profile,
    vehicle_summary,
    with_vehicle_family,
)
from app.i18n import (
    cost_basis_label,
    countdown_short,
    country_label,
    current_lang,
    fmt_date,
    fmt_datetime,
    fmt_int,
    fmt_musd,
    fmt_pct,
    mission_type_label,
    orbit_label,
    source_label,
    status_label,
    t,
)
from app.theme import get_palette

WINDOW_DAYS = {6: 182, 12: 365, 24: 730}


def _divider(top: int = 14, bottom: int = 10) -> None:
    st.markdown(
        '<div style="border-top:1px solid '
        f'{get_palette().border};margin:{top}px 0 {bottom}px 0;"></div>',
        unsafe_allow_html=True,
    )


def _identity(profile: dict, lang: str) -> None:
    last = profile["last_launch"]
    nxt = profile["next_launch"]
    last_text = t(lang, "veh_no_recent")
    if last is not None:
        last_text = f"{fmt_date(last['net_dt'], lang)} · {status_label(last['status_abbrev'], lang)}"
    next_text = t(lang, "veh_no_upcoming")
    if nxt is not None:
        seconds = (nxt["net_dt"] - utc_now()).total_seconds()
        next_text = f"{fmt_datetime(nxt['net_dt'], lang)} UTC · {countdown_short(seconds, lang)}"
    ui.fact_rows(
        [
            (t(lang, "veh_col_family"), profile["family"]),
            (t(lang, "cal_manufacturer"), profile["manufacturer"]),
            (t(lang, "veh_fact_operator"), profile["provider"]),
            (t(lang, "veh_fact_country"), country_label(profile["country"], lang)),
            (t(lang, "veh_fact_flights"), fmt_int(profile["launches"], lang)),
            (t(lang, "veh_fact_success"), fmt_pct(profile["success_rate"], lang)),
            (t(lang, "veh_fact_upcoming"), fmt_int(profile["upcoming_total"], lang)),
            (t(lang, "veh_fact_last"), last_text),
            (t(lang, "veh_fact_next"), next_text),
        ],
        missing_label=t(lang, "not_provided"),
    )


def _cost_block(profile: dict, lang: str) -> None:
    cost = profile["cost"]
    upcoming = int(profile["upcoming_total"])
    ui.section_title(t(lang, "veh_cost_block"))
    if not cost:
        ui.fact_rows(
            [
                (t(lang, "veh_cost_launch"), t(lang, "veh_cost_missing")),
                (
                    t(lang, "veh_cost_planned"),
                    t(lang, "veh_cost_missing") if upcoming else t(lang, "veh_no_upcoming"),
                ),
            ],
            missing_label=t(lang, "not_provided"),
        )
        st.caption(t(lang, "veh_cost_missing_note"))
        return
    basis = cost_basis_label(cost["cost_basis"], lang)
    if cost["as_of"]:
        basis = f"{basis} · {cost['as_of']}"
    if upcoming:
        planned = (
            f"{fmt_musd(cost['cost_musd'] * upcoming, lang, 0)} · "
            f"{t(lang, 'veh_hover_flights', count=fmt_int(upcoming, lang))}"
        )
    else:
        planned = t(lang, "veh_no_upcoming")
    note = cost["note_fr"] if lang == "fr" else cost["note_en"]
    ui.fact_rows(
        [
            (t(lang, "veh_cost_launch"), fmt_musd(cost["cost_musd"], lang)),
            (t(lang, "veh_cost_basis"), basis),
            (t(lang, "veh_cost_planned"), planned),
            (t(lang, "veh_cost_source"), source_label(cost["source"], lang)),
            (t(lang, "veh_col_note"), note),
        ],
        missing_label=t(lang, "not_provided"),
    )
    url = cost["source_url"]
    if url:
        st.markdown(
            f'<div style="padding-top:8px;"><a href="{ui.escape_html(url)}" target="_blank" '
            f'rel="noopener" style="font-size:12px;">'
            f'{ui.escape_html(t(lang, "veh_cost_source_link"))}</a></div>',
            unsafe_allow_html=True,
        )


def _flights(profile: dict, lang: str, now: pd.Timestamp) -> None:
    upcoming = profile["upcoming_flights"]
    ui.section_title(t(lang, "veh_upcoming"))
    if upcoming.empty:
        st.caption(t(lang, "veh_no_upcoming"))
    else:
        ui.mission_timeline(
            [
                {
                    "badge": countdown_short((row["net_dt"] - now).total_seconds(), lang),
                    "name": row["name"],
                    "href": f"/missions?mission={row['id']}",
                    "provider": row["provider"],
                    "meta": f"{fmt_datetime(row['net_dt'], lang)} UTC · {row['site']}",
                }
                for _, row in upcoming.iterrows()
            ]
        )
    st.markdown('<div style="height:8px;"></div>', unsafe_allow_html=True)
    recent = profile["recent"]
    ui.section_title(t(lang, "veh_recent"))
    if recent.empty:
        st.caption(t(lang, "veh_no_recent"))
    else:
        ui.launch_rows(
            [
                {
                    "name": row["name"],
                    "meta": f"{fmt_date(row['net_dt'], lang)} · {row['site']}",
                    "chip": ui.status_chip(
                        row["status_abbrev"], status_label(row["status_abbrev"], lang)
                    ),
                }
                for _, row in recent.iterrows()
            ]
        )


def _distributions(profile: dict, lang: str) -> None:
    if not profile["scope_past"]:
        st.caption(t(lang, "veh_scope_planned"))
    columns = st.columns(4, gap="medium")
    blocks = [
        ("veh_fact_sites", "sites", False),
        ("veh_fact_pads", "pads", False),
        ("veh_fact_missions", "mission_types", True),
        ("veh_fact_orbits", "orbits", None),
    ]
    for column, (title_key, field, localize) in zip(columns, blocks):
        with column:
            ui.section_title(t(lang, title_key))
            values = profile[field]
            if not values:
                st.caption(t(lang, "veh_no_dist"))
                continue
            if field == "orbits":
                badges = "".join(
                    ui.orbit_badge(
                        orbit,
                        f"{orbit_label(orbit, lang)} · {fmt_int(int(count), lang)}",
                    )
                    for orbit, count in values.items()
                )
                st.markdown(
                    f'<div style="display:flex;flex-wrap:wrap;gap:6px;">{badges}</div>',
                    unsafe_allow_html=True,
                )
            else:
                label_for = mission_type_label if localize else (lambda value, code: value)
                ui.mini_list(
                    [
                        (label_for(name, lang), fmt_int(int(count), lang))
                        for name, count in values.items()
                    ]
                )


def _fleet_table(summary: pd.DataFrame, lang: str) -> None:
    if summary.empty:
        st.caption(t(lang, "veh_table_empty"))
        return

    def cost_cell(value) -> str:
        if value is None or value != value:
            return t(lang, "veh_cost_missing")
        return fmt_musd(value, lang)

    def planned_cell(row) -> str:
        if int(row["upcoming"]) <= 0:
            return t(lang, "veh_no_planned")
        if row["cost_musd"] is None or row["cost_musd"] != row["cost_musd"]:
            return t(lang, "veh_cost_missing")
        return fmt_musd(row["upcoming_cost_musd"], lang, 0)

    headers = {
        "vehicle": t(lang, "veh_col_vehicle"),
        "family": t(lang, "veh_col_family"),
        "country": t(lang, "veh_col_country"),
        "flights": t(lang, "veh_col_flights"),
        "planned": t(lang, "veh_col_planned"),
        "success": t(lang, "veh_col_success"),
        "cost": t(lang, "veh_col_cost"),
        "planned_cost": t(lang, "veh_col_planned_cost"),
        "last": t(lang, "veh_col_last"),
        "next": t(lang, "veh_col_next"),
    }
    table = pd.DataFrame(
        {
            headers["vehicle"]: summary["rocket"],
            headers["family"]: summary["family"],
            headers["country"]: [
                country_label(value, lang) if value else t(lang, "not_provided")
                for value in summary["country"]
            ],
            headers["flights"]: summary["launches"].astype(int),
            headers["planned"]: summary["upcoming"].astype(int),
            headers["success"]: summary["success_rate"] * 100,
            headers["cost"]: summary["cost_musd"].map(cost_cell),
            headers["planned_cost"]: summary.apply(planned_cell, axis=1),
            headers["last"]: summary["last_launch"].dt.tz_convert(None).dt.normalize(),
            headers["next"]: summary["next_launch"].dt.tz_convert(None).dt.normalize(),
        }
    )
    date_format = "DD/MM/YYYY" if lang == "fr" else "MMM D, YYYY"
    config = {
        headers["vehicle"]: st.column_config.TextColumn(width=200),
        headers["family"]: st.column_config.TextColumn(width=100),
        headers["country"]: st.column_config.TextColumn(width=95),
        headers["flights"]: st.column_config.NumberColumn(width=75, format="localized"),
        headers["planned"]: st.column_config.NumberColumn(width=95, format="localized"),
        headers["success"]: st.column_config.NumberColumn(width=100, format="localized"),
        headers["cost"]: st.column_config.TextColumn(width=155),
        headers["planned_cost"]: st.column_config.TextColumn(width=145),
        headers["last"]: st.column_config.DateColumn(width=100, format=date_format),
        headers["next"]: st.column_config.DateColumn(width=100, format=date_format),
    }
    st.dataframe(
        table,
        key="veh_fleet_table",
        hide_index=True,
        width="stretch",
        height=520,
        column_config=config,
    )


def _cost_table(priced: pd.DataFrame, lang: str) -> None:
    data = priced.sort_values(
        ["upcoming_cost_musd", "cost_musd", "rocket"],
        ascending=[False, False, True],
        na_position="last",
    )
    note_col = "note_fr" if lang == "fr" else "note_en"
    headers = {
        "vehicle": t(lang, "veh_col_vehicle"),
        "family": t(lang, "veh_col_family"),
        "cost": t(lang, "veh_col_cost"),
        "basis": t(lang, "veh_col_basis"),
        "planned": t(lang, "veh_col_planned"),
        "planned_cost": t(lang, "veh_col_planned_cost"),
        "source": t(lang, "veh_col_source"),
        "asof": t(lang, "veh_col_asof"),
        "note": t(lang, "veh_col_note"),
        "link": t(lang, "veh_col_link"),
    }
    table = pd.DataFrame(
        {
            headers["vehicle"]: data["rocket"],
            headers["family"]: data["family"],
            headers["cost"]: data["cost_musd"],
            headers["basis"]: data["cost_basis"].map(
                lambda value: cost_basis_label(value, lang)
            ),
            headers["planned"]: data["upcoming"].astype(int),
            headers["planned_cost"]: data["upcoming_cost_musd"],
            headers["source"]: data["source"].map(lambda value: source_label(value, lang)),
            headers["asof"]: data["as_of"],
            headers["note"]: data[note_col],
            headers["link"]: data["source_url"],
        }
    )
    config = {
        headers["vehicle"]: st.column_config.TextColumn(width=190),
        headers["family"]: st.column_config.TextColumn(width=100),
        headers["cost"]: st.column_config.NumberColumn(width=100, format="localized"),
        headers["basis"]: st.column_config.TextColumn(width=130),
        headers["planned"]: st.column_config.NumberColumn(width=95, format="localized"),
        headers["planned_cost"]: st.column_config.NumberColumn(width=115, format="localized"),
        headers["source"]: st.column_config.TextColumn(width=190),
        headers["asof"]: st.column_config.TextColumn(width=95),
        headers["note"]: st.column_config.TextColumn(width=300),
        headers["link"]: st.column_config.LinkColumn(
            width=70, display_text=t(lang, "veh_link_open")
        ),
    }
    st.dataframe(
        table,
        key="veh_cost_table",
        hide_index=True,
        width="stretch",
        height=430,
        column_config=config,
    )


def render() -> None:
    lang = current_lang()
    frame = load_launches()
    ui.page_heading(t(lang, "veh_title"), t(lang, "veh_subtitle"))
    if frame.empty:
        st.info(t(lang, "data_missing"))
        return

    months = st.pills(
        t(lang, "veh_window"),
        [6, 12, 24],
        key="veh_window",
        default=12,
        format_func=lambda value: t(
            lang, {6: "st_w6", 12: "st_w12", 24: "st_w24"}[value]
        ),
    )
    st.caption(t(lang, "veh_window_caption"))
    past = previous(frame, within_days=WINDOW_DAYS[months])
    if past.empty:
        st.info(t(lang, "st_empty"))
        return

    window = with_vehicle_family(past)
    summary = vehicle_summary(past, frame)
    now = utc_now()

    vehicle_counts = window["rocket"].value_counts()
    family_counts = window["family"].value_counts()
    top_vehicle = vehicle_counts.index[0]
    top_family = family_counts.index[0]
    ui.kpi_cards(
        [
            {
                "label": t(lang, "veh_kpi_active"),
                "value": fmt_int(int(window["rocket"].nunique()), lang),
                "sub": t(lang, "veh_kpi_active_sub", count=fmt_int(len(window), lang)),
            },
            {
                "label": t(lang, "veh_kpi_family"),
                "value": top_family,
                "sub": t(
                    lang,
                    "veh_kpi_family_sub",
                    count=fmt_int(int(family_counts.iloc[0]), lang),
                    share=fmt_pct(family_counts.iloc[0] / len(window), lang),
                ),
            },
            {
                "label": t(lang, "veh_kpi_vehicle"),
                "value": top_vehicle,
                "sub": t(
                    lang,
                    "veh_kpi_vehicle_sub",
                    count=fmt_int(int(vehicle_counts.iloc[0]), lang),
                ),
            },
            {
                "label": t(lang, "veh_kpi_success"),
                "value": fmt_pct(success_rate(window), lang),
                "sub": t(
                    lang,
                    "veh_kpi_success_sub",
                    count=fmt_int(len(completed(window)), lang),
                ),
            },
        ]
    )

    left, right = st.columns(2, gap="medium")
    with left, st.container(border=True):
        ui.section_title(t(lang, "veh_top"))
        st.caption(t(lang, "veh_top_sub"))
        st.plotly_chart(
            charts.top_vehicles_figure(window, lang),
            width="stretch",
            config={"displayModeBar": False},
        )
    with right, st.container(border=True):
        ui.section_title(t(lang, "veh_families"))
        st.caption(t(lang, "veh_families_sub"))
        st.plotly_chart(
            charts.family_mix_figure(window, lang),
            width="stretch",
            config={"displayModeBar": False},
        )

    left, right = st.columns(2, gap="medium")
    with left, st.container(border=True):
        ui.section_title(t(lang, "veh_trend"))
        st.caption(t(lang, "veh_trend_sub"))
        st.plotly_chart(
            charts.family_trend_figure(window, lang),
            width="stretch",
            config={"displayModeBar": False},
        )
    with right, st.container(border=True):
        ui.section_title(t(lang, "veh_scatter"))
        st.caption(t(lang, "veh_scatter_sub"))
        st.plotly_chart(
            charts.vehicle_scatter_figure(window, lang, height=340),
            width="stretch",
            config={"displayModeBar": False},
        )

    with st.container(border=True):
        ui.section_title(t(lang, "veh_sheet"))
        options = summary["rocket"].tolist()
        pick_col, _ = st.columns([1, 2], gap="medium")
        with pick_col:
            selected = st.selectbox(
                t(lang, "veh_pick"),
                options,
                key="veh_pick",
            )
        profile = vehicle_profile(past, frame, selected)
        if profile is None:
            st.info(t(lang, "veh_table_empty"))
        else:
            left, right = st.columns([1, 1.15], gap="large")
            with left:
                _identity(profile, lang)
                _divider()
                _cost_block(profile, lang)
            with right:
                _flights(profile, lang, now)
            _divider(top=16, bottom=10)
            _distributions(profile, lang)

    _divider(top=20, bottom=12)
    with st.container(border=True):
        ui.section_title(t(lang, "veh_table"))
        st.caption(t(lang, "veh_table_sub"))
        _fleet_table(summary, lang)

    overview = cost_overview(summary)
    priced = summary[summary["cost_musd"].notna()]
    planned = summary[summary["upcoming"] > 0]
    planned_priced = planned[planned["cost_musd"].notna()]
    unpriced = planned[planned["cost_musd"].isna()].sort_values(
        ["upcoming", "rocket"], ascending=[False, True]
    )
    sls_cost = float(
        summary.loc[summary["cost_basis"] == "program", "upcoming_cost_musd"].sum()
    )
    total_cost = overview["upcoming_cost"]
    uncovered = overview["upcoming_total"] - overview["upcoming_priced"]
    coverage = (
        overview["upcoming_priced"] / overview["upcoming_total"]
        if overview["upcoming_total"]
        else None
    )

    _divider(top=24, bottom=12)
    ui.section_title(t(lang, "veh_costs_title"))
    st.caption(t(lang, "veh_costs_intro"))
    ui.kpi_cards(
        [
            {
                "label": t(lang, "veh_cost_kpi_covered"),
                "value": (
                    f"{fmt_int(overview['upcoming_priced'], lang)} / "
                    f"{fmt_int(overview['upcoming_total'], lang)}"
                ),
                "sub": t(
                    lang,
                    "veh_cost_kpi_covered_sub",
                    pct=fmt_pct(coverage, lang),
                    count=fmt_int(uncovered, lang),
                ),
            },
            {
                "label": t(lang, "veh_cost_kpi_total"),
                "value": fmt_musd(total_cost, lang, 0),
                "sub": t(
                    lang,
                    "veh_cost_kpi_total_sub",
                    value=fmt_musd(total_cost - sls_cost, lang, 0),
                ),
            },
            {
                "label": t(lang, "veh_cost_kpi_vehicles"),
                "value": (
                    f"{fmt_int(overview['vehicles_priced'], lang)} / "
                    f"{fmt_int(overview['vehicles_total'], lang)}"
                ),
                "sub": t(
                    lang,
                    "veh_cost_kpi_vehicles_sub",
                    priced=fmt_int(len(planned_priced), lang),
                    planned=fmt_int(len(planned), lang),
                ),
            },
            {
                "label": t(lang, "veh_cost_kpi_median"),
                "value": (
                    fmt_musd(overview["median_cost"], lang, 0)
                    if overview["median_cost"] is not None
                    else t(lang, "no_value")
                ),
                "sub": t(
                    lang,
                    "veh_cost_kpi_median_sub",
                    count=fmt_int(overview["vehicles_priced"], lang),
                ),
            },
        ]
    )

    left, right = st.columns([1.25, 1], gap="medium")
    with left, st.container(border=True):
        ui.section_title(t(lang, "veh_cost_chart"))
        st.caption(t(lang, "veh_cost_chart_sub"))
        st.plotly_chart(
            charts.planned_cost_figure(summary, lang, height=340),
            width="stretch",
            config={"displayModeBar": False},
        )
    with right, st.container(border=True):
        ui.section_title(t(lang, "veh_cost_unpriced"))
        if unpriced.empty:
            st.caption(t(lang, "veh_cost_unpriced_none"))
        else:
            st.caption(
                t(
                    lang,
                    "veh_cost_unpriced_sub",
                    count=fmt_int(int(unpriced["upcoming"].sum()), lang),
                )
            )
            ui.mini_list(
                [
                    (
                        row["rocket"],
                        t(
                            lang,
                            "veh_cost_unpriced_item",
                            count=fmt_int(int(row["upcoming"]), lang),
                        ),
                    )
                    for _, row in unpriced.iterrows()
                ]
            )

    if not priced.empty:
        with st.container(border=True):
            ui.section_title(t(lang, "veh_cost_table"))
            st.caption(t(lang, "veh_cost_table_sub"))
            _cost_table(priced, lang)
            st.caption(t(lang, "veh_cost_sources_note"))
