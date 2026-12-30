"""Access to the launch dataset and derived indicators."""

from __future__ import annotations

import json
from datetime import timedelta
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "launches.csv"
META_PATH = ROOT / "data" / "last_refresh.json"
TRANSLATIONS_PATH = ROOT / "data" / "translations_fr.json"
VERSION_PATH = ROOT / "VERSION"
COSTS_PATH = ROOT / "data" / "vehicle_costs.csv"

SUCCESS_STATES = ("Success", "Deployed")
COMPLETED_STATES = ("Success", "Deployed", "Failure", "Partial Failure")
COST_COLUMNS = [
    "rocket",
    "family",
    "cost_musd",
    "cost_basis",
    "source",
    "source_url",
    "as_of",
    "note_fr",
    "note_en",
]


@st.cache_data(ttl=600)
def load_launches() -> pd.DataFrame:
    """Load the refreshed dataset, index launches by UTC date and join translations."""
    if not CSV_PATH.exists():
        return pd.DataFrame()
    frame = pd.read_csv(CSV_PATH)
    frame["net_dt"] = pd.to_datetime(frame["net"], errors="coerce", utc=True)
    frame = frame.dropna(subset=["net_dt"]).sort_values("net_dt").reset_index(drop=True)
    if TRANSLATIONS_PATH.exists():
        translations = json.loads(TRANSLATIONS_PATH.read_text(encoding="utf-8"))
        frame["mission_description_fr"] = frame["id"].map(translations).fillna("")
    else:
        frame["mission_description_fr"] = ""
    return frame


def load_meta() -> dict | None:
    if META_PATH.exists():
        return json.loads(META_PATH.read_text(encoding="utf-8"))
    return None


def load_version() -> str:
    if VERSION_PATH.exists():
        return VERSION_PATH.read_text(encoding="utf-8").strip() or "0.0.0"
    return "0.0.0"


def description_for(row, lang: str) -> str:
    """Mission description in the active language, with English fallback."""
    if lang == "fr" and row.get("mission_description_fr"):
        return str(row["mission_description_fr"])
    return str(row.get("mission_description") or "")


def utc_now() -> pd.Timestamp:
    return pd.Timestamp.now(tz="utc")


def upcoming(frame: pd.DataFrame, within_days: int | None = None) -> pd.DataFrame:
    now = utc_now()
    mask = frame["net_dt"] >= now
    if within_days is not None:
        mask &= frame["net_dt"] <= now + timedelta(days=within_days)
    return frame[mask]


def previous(frame: pd.DataFrame, within_days: int | None = None) -> pd.DataFrame:
    now = utc_now()
    mask = frame["net_dt"] < now
    if within_days is not None:
        mask &= frame["net_dt"] >= now - timedelta(days=within_days)
    return frame[mask]


def completed(frame: pd.DataFrame) -> pd.DataFrame:
    return frame[frame["status_abbrev"].isin(COMPLETED_STATES)]


def success_rate(frame: pd.DataFrame) -> float | None:
    done = completed(frame)
    if done.empty:
        return None
    return float(done["status_abbrev"].isin(SUCCESS_STATES).mean())


def next_launch(frame: pd.DataFrame):
    future = upcoming(frame)
    if future.empty:
        return None
    return future.iloc[0]


def distinct_providers(frame: pd.DataFrame) -> int:
    return int(frame["provider"].dropna().nunique())


def active_sites(frame: pd.DataFrame) -> pd.DataFrame:
    """One row per launch site with coordinates and launch count."""
    sites = (
        frame.dropna(subset=["latitude", "longitude"])
        .groupby(["site", "pad_country", "latitude", "longitude"], dropna=False)
        .size()
        .reset_index(name="launches")
    )
    return sites.sort_values("launches", ascending=False).reset_index(drop=True)


@st.cache_data(ttl=600)
def load_costs() -> pd.DataFrame:
    """Load reference launch costs per vehicle from the curated open source table."""
    if not COSTS_PATH.exists():
        return pd.DataFrame(columns=COST_COLUMNS)
    costs = pd.read_csv(COSTS_PATH)
    costs["cost_musd"] = pd.to_numeric(costs["cost_musd"], errors="coerce")
    costs = costs.dropna(subset=["rocket", "cost_musd"]).copy()
    for column in COST_COLUMNS:
        if column not in costs.columns:
            costs[column] = ""
    costs["as_of"] = costs["as_of"].astype(str)
    for column in ("family", "cost_basis", "source", "source_url", "note_fr", "note_en"):
        costs[column] = costs[column].fillna("").astype(str)
    return costs[COST_COLUMNS].reset_index(drop=True)


FAMILY_FALLBACK = {
    "Ceres-2": "Ceres-1",
    "Gaganyaan Abort Test Booster": "Gaganyaan",
    "Gravity-1": "Gravity",
    "Gravity-2": "Gravity",
    "Hyperbola-3": "Hyperbola",
    "Nebula-1": "Nebula",
    "New Shepard": "New Shepard",
    "Pallas-1": "Pallas",
    "Tianlong-3": "Tianlong",
}


def vehicle_family(frame: pd.DataFrame) -> pd.Series:
    """Rocket family, falling back on the vehicle name when the family is missing."""
    family = frame["rocket_family"].fillna("").astype(str).str.strip()
    rocket = frame["rocket"].fillna("").astype(str).str.strip()
    fallback = rocket.str.split().str[0].replace(FAMILY_FALLBACK)
    return family.mask(family == "", fallback)


def with_vehicle_family(frame: pd.DataFrame) -> pd.DataFrame:
    data = frame.copy()
    data["family"] = vehicle_family(data)
    return data


def with_launch_costs(frame: pd.DataFrame) -> pd.DataFrame:
    """Attach the resolved rocket family and reference cost fields to launches."""
    data = with_vehicle_family(frame)
    previous_costs = [
        column
        for column in (
            "cost_musd",
            "cost_basis",
            "cost_source",
            "cost_source_url",
            "cost_as_of",
            "cost_note_fr",
            "cost_note_en",
        )
        if column in data.columns
    ]
    if previous_costs:
        data = data.drop(columns=previous_costs)
    costs = load_costs().drop_duplicates("rocket")
    cost_frame = costs[
        ["rocket", "cost_musd", "cost_basis", "source", "source_url", "as_of", "note_fr", "note_en"]
    ].rename(
        columns={
            "source": "cost_source",
            "source_url": "cost_source_url",
            "as_of": "cost_as_of",
            "note_fr": "cost_note_fr",
            "note_en": "cost_note_en",
        }
    )
    merged = data.merge(cost_frame, on="rocket", how="left")
    for column in (
        "cost_basis",
        "cost_source",
        "cost_source_url",
        "cost_as_of",
        "cost_note_fr",
        "cost_note_en",
    ):
        merged[column] = merged[column].fillna("").astype(str)
    return merged


def _first_text(series: pd.Series) -> str:
    for value in series:
        if pd.notna(value) and str(value).strip():
            return str(value).strip()
    return ""


def vehicle_summary(window_frame: pd.DataFrame, full_frame: pd.DataFrame) -> pd.DataFrame:
    """One row per vehicle with window activity, upcoming flights and reference costs."""
    if full_frame.empty:
        return pd.DataFrame()
    now = utc_now()
    full = with_vehicle_family(full_frame)
    window = with_vehicle_family(window_frame)
    meta = (
        full.sort_values("net_dt")
        .groupby("rocket", sort=False)
        .agg(
            family=("family", "first"),
            manufacturer=("manufacturer", _first_text),
            provider=("provider", _first_text),
            country=("provider_country", _first_text),
        )
    )
    launches = window["rocket"].value_counts()
    done = completed(window)
    window_success = done["status_abbrev"].isin(SUCCESS_STATES).groupby(done["rocket"]).mean()
    past = full[full["net_dt"] < now]
    future = full[full["net_dt"] >= now]
    table = meta.copy()
    table["launches"] = table.index.map(launches).fillna(0).astype(int)
    table["upcoming"] = table.index.map(future["rocket"].value_counts()).fillna(0).astype(int)
    table["success_rate"] = table.index.map(window_success).astype(float)
    table["last_launch"] = table.index.map(past.groupby("rocket")["net_dt"].max())
    table["next_launch"] = table.index.map(future.groupby("rocket")["net_dt"].min())
    costs = load_costs().drop_duplicates("rocket").set_index("rocket")
    cost_columns = ["cost_musd", "cost_basis", "source", "source_url", "as_of", "note_fr", "note_en"]
    table = table.join(costs[cost_columns], how="left")
    table["upcoming_cost_musd"] = table["cost_musd"] * table["upcoming"]
    table.loc[table["cost_musd"].isna() | (table["upcoming"] <= 0), "upcoming_cost_musd"] = float("nan")
    for column in ("cost_basis", "source", "source_url", "as_of", "note_fr", "note_en"):
        table[column] = table[column].fillna("").astype(str)
    table = table.reset_index()
    order = table.sort_values(
        ["launches", "upcoming", "rocket"], ascending=[False, False, True]
    ).index
    return table.loc[order].reset_index(drop=True)


def cost_overview(summary: pd.DataFrame) -> dict:
    """Coverage and totals of the reference cost table for upcoming flights."""
    if summary.empty:
        return {
            "vehicles_total": 0,
            "vehicles_priced": 0,
            "upcoming_total": 0,
            "upcoming_priced": 0,
            "upcoming_cost": 0.0,
            "median_cost": None,
        }
    priced = summary[summary["cost_musd"].notna()]
    return {
        "vehicles_total": int(len(summary)),
        "vehicles_priced": int(len(priced)),
        "upcoming_total": int(summary["upcoming"].sum()),
        "upcoming_priced": int(priced["upcoming"].sum()),
        "upcoming_cost": float(priced["upcoming_cost_musd"].sum()),
        "median_cost": float(priced["cost_musd"].median()) if not priced.empty else None,
    }


def vehicle_profile(window_frame: pd.DataFrame, full_frame: pd.DataFrame,
                    rocket: str) -> dict | None:
    """Aggregates for one vehicle: window activity, actors, sites, orbits and flights."""
    rows = full_frame[full_frame["rocket"] == rocket].sort_values("net_dt")
    if rows.empty:
        return None
    now = utc_now()
    past = rows[rows["net_dt"] < now]
    planned = rows[rows["net_dt"] >= now]
    window_rows = window_frame[window_frame["rocket"] == rocket]
    scope = window_rows if not window_rows.empty else past
    scope_past = not scope.empty
    if scope.empty:
        scope = planned
    costs = load_costs()
    cost_rows = costs[costs["rocket"] == rocket]
    cost = cost_rows.iloc[0].to_dict() if not cost_rows.empty else None

    def top_values(column: str, limit: int) -> dict:
        values = scope[column].dropna().astype(str).str.strip()
        values = values[values != ""]
        return values.value_counts().head(limit).to_dict()

    return {
        "rocket": rocket,
        "family": vehicle_family(rows).iloc[0],
        "manufacturer": _first_text(rows["manufacturer"]),
        "provider": _first_text(rows["provider"]),
        "country": _first_text(rows["provider_country"]),
        "launches": int(len(window_rows)),
        "success_rate": success_rate(window_rows),
        "past_total": int(len(past)),
        "upcoming_total": int(len(planned)),
        "last_launch": past.iloc[-1] if not past.empty else None,
        "next_launch": planned.iloc[0] if not planned.empty else None,
        "upcoming_flights": planned.head(5),
        "sites": top_values("site", 4),
        "pads": top_values("pad", 4),
        "mission_types": top_values("mission_type", 4),
        "orbits": top_values("orbit", 6),
        "recent": past.sort_values("net_dt", ascending=False).head(5),
        "cost": cost,
        "scope_past": scope_past,
    }


def site_profile(window_frame: pd.DataFrame, full_frame: pd.DataFrame,
                 site_name: str) -> dict:
    """Aggregates for one launch site: activity, actors, recent and next flights."""
    window_rows = window_frame[window_frame["site"] == site_name]
    site_rows = full_frame[full_frame["site"] == site_name]
    now = utc_now()
    upcoming_rows = site_rows[site_rows["net_dt"] >= now].sort_values("net_dt")
    recent_rows = site_rows[site_rows["net_dt"] < now].sort_values(
        "net_dt", ascending=False
    )
    country = window_rows["pad_country"].dropna()
    if country.empty:
        country = site_rows["pad_country"].dropna()
    return {
        "country": country.iloc[0] if not country.empty else "",
        "launches": len(window_rows),
        "share": (len(window_rows) / len(window_frame)) if len(window_frame) else None,
        "success_rate": success_rate(window_rows),
        "rockets": [
            f"{rocket} ({count})"
            for rocket, count in window_rows["rocket"].value_counts().head(3).items()
        ],
        "providers": [
            f"{provider} ({count})"
            for provider, count in window_rows["provider"].value_counts().head(3).items()
        ],
        "upcoming": upcoming_rows.head(3),
        "recent": recent_rows.head(4),
        "upcoming_count": len(upcoming_rows),
    }
