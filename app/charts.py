"""Plotly builders shared by the overview, statistics and rockets pages.

The rockets page follows the identity of the project: a black base and its
gradients in light mode (light grays in dark mode), never the interactive blue.
"""

from __future__ import annotations

import html

import pandas as pd
import plotly.graph_objects as go

from app.data import COMPLETED_STATES, SUCCESS_STATES
from app.i18n import (
    country_label,
    fmt_int,
    fmt_musd,
    fmt_pct,
    month_label,
    status_label,
    t,
)
from app.theme import chart_layout, get_palette, status_color

# Monochrome ramps for the rockets page: black gradients in light mode,
# light gradients in dark mode, with a soft color for the "others" tail.
MONO_SERIES = {
    False: ["#16191F", "#2D323A", "#454C56", "#5E6671", "#7B838E", "#9AA1AC", "#BBC0C8"],
    True: ["#E8EDF7", "#D2D8E2", "#BCC3CF", "#A6AFBD", "#909CAB", "#7A8899", "#657487"],
}
OTHERS_COLOR = {False: "#D5D9E0", True: "#525F70"}
VEHICLE_RAMP = {False: ["#B9BFC8", "#5E6671", "#16191F"], True: ["#46536B", "#8FA3C2", "#E8EDF7"]}


def _hover(lang: str, left: str, right: str) -> str:
    separator = " : " if lang == "fr" else ": "
    return f"%{{{left}}}{separator}%{{{right}}}<extra></extra>"


def cadence_figure(frame: pd.DataFrame, lang: str, height: int = 280) -> go.Figure:
    """Launches per month over the given period, shaded by activity level."""
    palette = get_palette()
    series = (
        frame.groupby(frame["net_dt"].dt.tz_convert(None).dt.to_period("M"))
        .size()
        .sort_index()
    )
    labels = [month_label(period.to_timestamp(), lang) for period in series.index]
    fig = go.Figure(
        go.Bar(
            x=labels,
            y=series.values,
            marker={
                "color": series.values,
                "colorscale": [
                    [0, palette.cadence_low],
                    [0.55, palette.cadence_mid],
                    [1, palette.cadence_high],
                ],
                "showscale": False,
                "line": {"color": "rgba(0,0,0,0)", "width": 0},
            },
            hovertemplate=_hover(lang, "x", "y"),
        )
    )
    chart_layout(fig, height=height, palette=palette)
    fig.update_xaxes(tickangle=-40, tickfont={"size": 10})
    return fig


def status_figure(frame: pd.DataFrame, lang: str, height: int = 280) -> go.Figure:
    """Status distribution of completed and planned launches."""
    palette = get_palette()
    data = frame.copy()
    data["label"] = data["status_abbrev"].map(lambda abbrev: status_label(abbrev, lang))
    data["color"] = data["status_abbrev"].map(lambda abbrev: status_color(abbrev, palette))
    counts = (
        data.groupby(["label", "color"])
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
    )
    fig = go.Figure(
        go.Pie(
            labels=counts["label"],
            values=counts["count"],
            marker={"colors": counts["color"], "line": {"color": palette.card, "width": 2}},
            hole=0.62,
            textinfo="value",
            textfont={"color": palette.pie_text},
            sort=False,
            hovertemplate=_hover(lang, "label", "value") + " (%{percent})",
        )
    )
    chart_layout(fig, height=height, showlegend=True, palette=palette)
    return fig


def providers_figure(frame: pd.DataFrame, lang: str, height: int = 340) -> go.Figure:
    """Top providers by number of launches."""
    palette = get_palette()
    counts = frame["provider"].value_counts().head(12).iloc[::-1]
    fig = go.Figure(
        go.Bar(
            x=counts.values,
            y=counts.index,
            orientation="h",
            marker={"color": palette.ink},
            hovertemplate=_hover(lang, "y", "x"),
        )
    )
    chart_layout(fig, height=height, palette=palette)
    fig.update_xaxes(showgrid=True, gridcolor=palette.grid)
    fig.update_yaxes(showgrid=False)
    return fig


def countries_figure(frame: pd.DataFrame, lang: str, height: int = 340) -> go.Figure:
    """Launches by country of the launch site."""
    palette = get_palette()
    counts = frame["pad_country"].value_counts().head(12)
    fig = go.Figure(
        go.Bar(
            x=[country_label(country, lang) for country in counts.index],
            y=counts.values,
            marker={"color": palette.slate},
            hovertemplate=_hover(lang, "x", "y"),
        )
    )
    chart_layout(fig, height=height, palette=palette)
    fig.update_xaxes(tickangle=-35)
    return fig


def top_vehicles_figure(frame: pd.DataFrame, lang: str, height: int = 340) -> go.Figure:
    """Top ten rockets by number of flights in the window, black gradient."""
    palette = get_palette()
    low, mid, strong = VEHICLE_RAMP[palette.is_dark]
    counts = frame["rocket"].value_counts().head(10).iloc[::-1]
    fig = go.Figure(
        go.Bar(
            x=counts.values,
            y=counts.index,
            orientation="h",
            marker={
                "color": counts.values,
                "colorscale": [[0, low], [0.5, mid], [1, strong]],
                "showscale": False,
            },
            hovertemplate=_hover(lang, "y", "x"),
        )
    )
    chart_layout(fig, height=height, palette=palette)
    fig.update_xaxes(showgrid=True, gridcolor=palette.grid)
    fig.update_yaxes(showgrid=False, automargin=True)
    return fig


def family_mix_figure(frame: pd.DataFrame, lang: str, height: int = 340,
                      limit: int = 7) -> go.Figure:
    """Share of flights per family, black gradient donut with grouped remainder."""
    palette = get_palette()
    families = frame["family"] if "family" in frame.columns else frame["rocket"]
    counts = families.value_counts()
    top = counts.head(limit)
    rest = int(counts.iloc[limit:].sum())
    labels = [f"{name} ({fmt_int(int(count), lang)})" for name, count in top.items()]
    values = [int(count) for count in top.values]
    colors = MONO_SERIES[palette.is_dark][: len(top)]
    if rest > 0:
        labels.append(f"{t(lang, 'veh_other')} ({fmt_int(rest, lang)})")
        values.append(rest)
        colors.append(OTHERS_COLOR[palette.is_dark])
    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=values,
            marker={"colors": colors, "line": {"color": palette.card, "width": 2}},
            hole=0.62,
            sort=False,
            direction="clockwise",
            textinfo="none",
            domain={"x": [0.0, 0.58], "y": [0.0, 1.0]},
            hovertemplate="%{label}<br>%{percent}<extra></extra>",
        )
    )
    chart_layout(fig, height=height, showlegend=True, palette=palette)
    fig.update_layout(
        legend={
            "orientation": "v",
            "yanchor": "middle",
            "y": 0.5,
            "xanchor": "left",
            "x": 0.6,
            "font": {"size": 11, "color": palette.slate},
        },
        margin={"l": 4, "r": 4, "t": 4, "b": 4},
    )
    fig.add_annotation(
        x=0.29,
        y=0.5,
        xref="paper",
        yref="paper",
        text=f"<b>{fmt_int(int(counts.sum()), lang)}</b><br>{t(lang, 'veh_center')}",
        showarrow=False,
        font={"size": 15, "color": palette.ink},
        align="center",
    )
    return fig


def family_trend_figure(frame: pd.DataFrame, lang: str, height: int = 340,
                        families: int = 5) -> go.Figure:
    """Stacked monthly flights for the leading families and the remainder."""
    palette = get_palette()
    data = frame.copy()
    data["month"] = data["net_dt"].dt.tz_convert(None).dt.to_period("M")
    counts = data["family"].value_counts()
    top = counts.head(families).index.tolist()
    others = t(lang, "veh_other")
    data["group"] = data["family"].where(data["family"].isin(top), others)
    periods = pd.period_range(data["month"].min(), data["month"].max(), freq="M")
    pivot = pd.crosstab(data["month"], data["group"]).reindex(periods, fill_value=0)
    order = top + ([others] if others in pivot.columns else [])
    labels = [month_label(period.to_timestamp(), lang) for period in periods]
    fig = go.Figure()
    for index, name in enumerate(order):
        series = MONO_SERIES[palette.is_dark]
        color = (
            OTHERS_COLOR[palette.is_dark]
            if name == others and name not in top
            else series[index % len(series)]
        )
        fig.add_trace(
            go.Bar(
                name=name,
                x=labels,
                y=pivot[name].values,
                marker={"color": color},
                hovertemplate="%{x} · %{y}<extra>%{fullData.name}</extra>",
            )
        )
    chart_layout(fig, height=height, showlegend=True, palette=palette)
    fig.update_layout(
        barmode="stack",
        bargap=0.25,
        margin={"l": 4, "r": 4, "t": 64, "b": 4},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.0,
            "xanchor": "left",
            "x": 0.0,
            "font": {"size": 11, "color": palette.slate},
        },
    )
    fig.update_xaxes(tickangle=-40, tickfont={"size": 10})
    return fig


def vehicle_scatter_figure(frame: pd.DataFrame, lang: str, height: int = 360) -> go.Figure:
    """Flights against success rate per rocket, on a logarithmic flight axis."""
    palette = get_palette()
    rows = []
    for rocket, group in frame.groupby("rocket"):
        done = group[group["status_abbrev"].isin(COMPLETED_STATES)]
        if done.empty:
            continue
        successes = int(done["status_abbrev"].isin(SUCCESS_STATES).sum())
        rows.append(
            {
                "rocket": rocket,
                "flights": int(len(group)),
                "sr": successes / len(done),
                "failures": int(len(done) - successes),
            }
        )
    fig = go.Figure()
    if rows:
        data = pd.DataFrame(rows).sort_values(
            ["flights", "rocket"], ascending=[False, True]
        ).reset_index(drop=True)
        top_two = list(data.head(2)["rocket"])
        labels = []
        positions = []
        for _, row in data.iterrows():
            if row["rocket"] == top_two[0]:
                labels.append(row["rocket"])
                positions.append("middle left")
            elif len(top_two) > 1 and row["rocket"] == top_two[1]:
                labels.append(row["rocket"])
                positions.append("top center")
            else:
                labels.append("")
                positions.append("top center")
        hover = []
        for _, row in data.iterrows():
            parts = [
                t(lang, "veh_hover_flights", count=fmt_int(row["flights"], lang)),
                fmt_pct(row["sr"], lang),
            ]
            if row["failures"]:
                parts.append(
                    t(lang, "veh_hover_failures", count=fmt_int(int(row["failures"]), lang))
                )
            hover.append(row["rocket"] + "<br>" + " · ".join(parts))
        sizes = 9 + data["flights"].pow(0.5) * 1.15
        colors = [palette.ink if sr >= 1 else palette.mist for sr in data["sr"]]
        fig.add_trace(
            go.Scatter(
                x=data["flights"],
                y=data["sr"],
                mode="markers+text",
                text=labels,
                textposition=positions,
                textfont={"size": 10, "color": palette.slate},
                hovertext=hover,
                hoverinfo="text",
                marker={
                    "size": sizes,
                    "color": colors,
                    "opacity": 0.8,
                    "line": {"color": palette.card, "width": 1.5},
                },
            )
        )
    chart_layout(fig, height=height, palette=palette)
    y_ticks = [0, 0.25, 0.5, 0.75, 1.0]
    y_labels = [f"{int(value * 100)} %" if lang == "fr" else f"{int(value * 100)}%"
                for value in y_ticks]
    fig.update_xaxes(
        type="log",
        range=[-0.08, 2.34],
        tickvals=[1, 2, 5, 10, 20, 50, 100],
        ticktext=["1", "2", "5", "10", "20", "50", "100"],
        showgrid=True,
        gridcolor=palette.grid,
        automargin=True,
        title={"text": t(lang, "veh_scatter_x"), "font": {"size": 11, "color": palette.slate}},
    )
    fig.update_yaxes(
        range=[-0.1, 1.14],
        tickvals=y_ticks,
        ticktext=y_labels,
        automargin=True,
        title={"text": t(lang, "veh_scatter_y"), "font": {"size": 11, "color": palette.slate}},
    )
    fig.update_layout(margin={"l": 4, "r": 14, "t": 14, "b": 4})
    return fig


def planned_cost_figure(summary: pd.DataFrame, lang: str, height: int = 340,
                        limit: int = 10) -> go.Figure:
    """Indicative cost of planned flights for the top rockets, log axis."""
    palette = get_palette()
    data = summary[summary["upcoming_cost_musd"].notna() & (summary["upcoming"] > 0)]
    data = data.sort_values(
        ["upcoming_cost_musd", "rocket"], ascending=[False, True]
    ).head(limit).iloc[::-1]
    fig = go.Figure()
    if not data.empty:
        hover = [
            row.rocket
            + "<br>"
            + t(
                lang,
                "veh_cost_hover",
                count=fmt_int(int(row.upcoming), lang),
                cost=fmt_musd(row.upcoming_cost_musd, lang, 0),
            )
            for row in data.itertuples()
        ]
        colors = [palette.mist if basis == "program" else palette.ink
                  for basis in data["cost_basis"]]
        fig.add_trace(
            go.Bar(
                x=data["upcoming_cost_musd"],
                y=data["rocket"],
                orientation="h",
                marker={"color": colors},
                hovertext=hover,
                hoverinfo="text",
            )
        )
    chart_layout(fig, height=height, palette=palette)
    ticks = [100, 300, 1000, 3000, 10000]
    fig.update_xaxes(
        type="log",
        tickvals=ticks,
        ticktext=[fmt_int(value, lang) for value in ticks],
        showgrid=True,
        gridcolor=palette.grid,
        automargin=True,
        title={"text": t(lang, "veh_cost_chart_x"), "font": {"size": 11, "color": palette.slate}},
    )
    fig.update_yaxes(showgrid=False, automargin=True)
    fig.update_layout(margin={"l": 4, "r": 14, "t": 10, "b": 4})
    return fig


def sites_map(sites: pd.DataFrame, lang: str, height: int | None = None,
              focus: dict | None = None) -> go.Figure:
    """World map of active launch sites, shaded by launch count, focused on demand."""
    palette = get_palette()
    if height is None:
        height = 288 if focus else 380
    labels = [
        f"{html.escape(str(site))}<br>{html.escape(country_label(country, lang))} · {count}"
        for site, country, count in zip(sites["site"], sites["pad_country"], sites["launches"])
    ]
    sizes = 6 + (sites["launches"] ** 0.5) * 2.2
    line_width = sites["launches"].map(lambda value: 1)
    if focus:
        boosted = sites["site"] == focus["name"]
        sizes = sizes + boosted * 16
        line_width = line_width + boosted * 2
    fig = go.Figure(
        go.Scattergeo(
            lat=sites["latitude"],
            lon=sites["longitude"],
            text=labels,
            mode="markers",
            marker={
                "size": sizes,
                "color": sites["launches"],
                "colorscale": [
                    [0, palette.map_scale_low],
                    [1, palette.map_scale_high],
                ],
                "showscale": False,
                "opacity": 0.9,
                "line": {"color": palette.card, "width": line_width},
            },
            hoverinfo="text",
        )
    )
    geo_config = dict(
        projection_type="natural earth",
        showland=True,
        landcolor=palette.map_land,
        showcountries=True,
        countrycolor=palette.border,
        showcoastlines=True,
        coastlinecolor=palette.border,
        showocean=True,
        oceancolor=palette.map_water,
        showlakes=True,
        lakecolor=palette.map_water,
        bgcolor="rgba(0,0,0,0)",
        showframe=False,
    )
    if focus:
        geo_config["center"] = {"lat": focus["lat"], "lon": focus["lon"]}
        geo_config["projection_scale"] = 8
    fig.update_geos(**geo_config)
    fig.update_layout(
        height=height,
        paper_bgcolor=palette.card,
        margin={"l": 0, "r": 0, "t": 0, "b": 0},
        dragmode=False,
    )
    return fig
