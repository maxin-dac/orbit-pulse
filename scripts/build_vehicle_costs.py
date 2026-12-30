"""Build the vehicle cost reference table used by the vehicles page.

The table merges the internal launch history with public reference prices and
estimates gathered from open sources: Next Spaceflight, Launch Library 2
figures relayed by everylaunch.space, the CC-BY-4.0 compilation
juliensimon/launch-cost-to-leo, Rocket Lab, RFA, Stoke Space and press
reports. Costs are expressed in millions of US dollars per launch.
"""

from __future__ import annotations

import csv
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LAUNCHES_PATH = ROOT / "data" / "launches.csv"
HISTORY_PATH = ROOT / "dashboard" / "Data" / "missions_historiques.csv"
OUTPUT_PATH = ROOT / "data" / "vehicle_costs.csv"

HF_URL = "https://huggingface.co/datasets/juliensimon/launch-cost-to-leo"
NSF = "Next Spaceflight"

FIELDS = [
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

HISTORY_SOURCE = "Internal history"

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

HISTORY_VARIANTS = {
    "Falcon 9": ("Falcon 9 Block 5", "Variante Block 5", "Block 5 variant"),
    "LVM-3 (GSLV Mk III)": ("GSLV Mk III", "Libellé historique GSLV Mk III", "Historical label GSLV Mk III"),
    "PSLV": ("PSLV-XL", "Référence PSLV-XL", "PSLV-XL reference"),
    "PSLV-DL": ("PSLV-CA", "Référence variantes légères PSLV-CA / QL", "Light PSLV-CA / QL variant reference"),
    "Epsilon S": ("Epsilon PBS", "Référence famille Epsilon", "Epsilon family reference"),
}

EXTERNAL = [
    ("Ariane 6", 88.0, "list", NSF, "https://nextspaceflight.com/rockets/92", 2026,
     "Tarif affiché pour la version Ariane 62", "Listed price for the Ariane 62 version"),
    ("Ariane 62", 88.0, "list", NSF, "https://nextspaceflight.com/rockets/92", 2026,
     "Tarif affiché sur la fiche véhicule", "Price listed on the vehicle page"),
    ("Ariane 64", 106.0, "list", NSF, "https://nextspaceflight.com/rockets/92", 2026,
     "Tarif affiché sur la fiche véhicule", "Price listed on the vehicle page"),
    ("Astra Rocket 4", 5.0, "list", NSF, "https://nextspaceflight.com/rockets/283", 2026,
     "Tarif affiché sur la fiche véhicule", "Price listed on the vehicle page"),
    ("Atlas V N22", 110.0, "estimate", "Launch Library 2 (via spacelaunchschedule.com)",
     "https://spacelaunchschedule.com/launch/atlas-v-n22-starliner-1", 2019,
     "Configuration habitée Starliner, estimation", "Starliner crew configuration, estimate"),
    ("Ceres-1S", 4.38, "list", NSF, "https://nextspaceflight.com/rockets/225", 2026,
     "Tarif de la famille Ceres 1", "Ceres 1 family price"),
    ("Eris-1", 7.0, "estimate", "NewSpace Index",
     "https://www.newspace.im/launchers/gilmour-space-technologies", 2025,
     "Estimation de NewSpace Index, tarif non publié", "NewSpace Index estimate, no published price"),
    ("Firefly Alpha", 15.0, "list", f"{NSF} / Firefly Aerospace",
     "https://nextspaceflight.com/rockets/62", 2026,
     "Tarif catalogue", "List price"),
    ("Firefly Alpha Block 2", 15.0, "list", "Firefly Aerospace / Orbital Intel",
     "https://orbital-intel.com/news/firefly-alpha-block-2-targets-late-summer-debut", 2026,
     "Prix dédié annoncé pour Alpha Block 2", "Quoted dedicated price for Alpha Block 2"),
    ("Gravity-1", 27.22, "list", NSF, "https://nextspaceflight.com/rockets/294", 2026,
     "Tarif affiché sur la fiche véhicule", "Price listed on the vehicle page"),
    ("H3", 50.0, "list", NSF, "https://nextspaceflight.com/rockets/105", 2026,
     "Tarif cible affiché pour la famille H3", "Target price listed for the H3 family"),
    ("H3-22", 50.0, "list", NSF, "https://nextspaceflight.com/rockets/105", 2026,
     "Tarif cible affiché pour la famille H3", "Target price listed for the H3 family"),
    ("H3-24", 50.0, "list", NSF, "https://nextspaceflight.com/rockets/105", 2026,
     "Tarif cible affiché pour la famille H3", "Target price listed for the H3 family"),
    ("H3-30", 50.0, "list", NSF, "https://nextspaceflight.com/rockets/105", 2026,
     "Tarif cible affiché pour la famille H3", "Target price listed for the H3 family"),
    ("HANBIT-Nano", 2.7, "estimate", "Innospace / Chosun Biz",
     "https://biz.chosun.com/en/en-finance/2025/10/28/ZR4TNOENGZFUHMOFUWTJZC43KM/", 2025,
     "Estimation à partir du prix au kg visé (27 à 33 k$ pour 90 kg)",
     "Estimate from target price per kg ($27k to $33k for 90 kg)"),
    ("KAIROS", 9.0, "list", NSF, "https://nextspaceflight.com/rockets/297", 2026,
     "Tarif affiché sur la fiche véhicule", "Price listed on the vehicle page"),
    ("Long March 2C/YZ-1S", 30.8, "list", NSF, "https://nextspaceflight.com/rockets/111", 2026,
     "Variante du Long March 2C", "Long March 2C variant"),
    ("Long March 2F/G", 45.0, "estimate", "juliensimon/launch-cost-to-leo (CC-BY-4.0)", HF_URL, 2024,
     "Référence Long March 2F", "Long March 2F reference"),
    ("Long March 5", 60.0, "estimate", "juliensimon/launch-cost-to-leo (CC-BY-4.0)", HF_URL, 2024,
     "Estimation CASC / analystes", "CASC / analyst estimate"),
    ("Long March 5B", 55.0, "estimate", "juliensimon/launch-cost-to-leo (CC-BY-4.0)", HF_URL, 2024,
     "Estimation CASC / analystes", "CASC / analyst estimate"),
    ("Neutron", 70.0, "list", "Rocket Lab / Payload (2026)",
     "https://payloadspace.com/rocket-lab-ups-neutron-launch-price-ahead-of-27-debut/", 2026,
     "Tarif dédié relevé à 70 M$ (52,5 M$ auparavant)",
     "Dedicated price raised to $70M (previously $52.5M)"),
    ("New Glenn", 68.0, "estimate", "juliensimon/launch-cost-to-leo (CC-BY-4.0)", HF_URL, 2024,
     "Estimation d'analystes, Blue Origin ne publie pas de tarif",
     "Analyst estimate, Blue Origin does not publish a price"),
    ("Nova", 3.0, "target", "Stoke Space / Orbital Intel",
     "https://orbital-intel.com/news/stoke-space-nova-booster-arrives-moses-lake-debut-launch", 2026,
     "Objectif de prix évoqué, tarif non publié", "Reported target price, no published price"),
    ("Nuri", 30.0, "estimate", "juliensimon/launch-cost-to-leo (CC-BY-4.0)", HF_URL, 2024,
     "Données budgétaires KARI", "KARI budget data"),
    ("RFA One", 3.5, "target", "Rocket Factory Augsburg (2021)",
     "https://www.rfa.space/german-microlauncher-start-up-rocket-factory-announces-unrivalled-low-price-of-eur-3-million-per-rocket-launch/",
     2021, "Objectif de 3 M€ par vol", "€3M per launch target"),
    ("Soyuz 2.1b/Volga", 25.0, "list", NSF, "https://nextspaceflight.com/rockets/142", 2026,
     "Variante Fregat / Volga", "Fregat / Volga variant"),
    ("Space Launch System (SLS)", 2200.0, "program", "NASA / Wikipedia",
     "https://en.wikipedia.org/wiki/Space_Launch_System", 2024,
     "Coût de production et d'exploitation du lanceur, hors Orion",
     "Rocket production and operations cost, excluding Orion"),
    ("Spectrum", 11.7, "target", "moontomars.space",
     "https://www.moontomars.space/space-companies/isar-aerospace", 2026,
     "Objectif d'environ 10 M€ par vol, converti en dollars",
     "Aimed at about €10M per launch, converted to dollars"),
    ("SR75", 4.1, "estimate", "NewSpace Index (Bloomberg)",
     "https://newspace.im/launchers/hyimpulse", 2021,
     "Vol suborbital, coût indicatif", "Suborbital flight, indicative cost"),
    ("SSLV", 5.0, "estimate", "juliensimon/launch-cost-to-leo (CC-BY-4.0)", HF_URL, 2024,
     "Estimation issue de la compilation ouverte (coût de fabrication ISRO)",
     "Estimate from the open compilation (ISRO manufacturing cost)"),
    ("Starship", 10.0, "target", "juliensimon/launch-cost-to-leo (CC-BY-4.0)", HF_URL, 2024,
     "Objectif annoncé par SpaceX pour un vol réutilisable", "SpaceX stated goal for a reusable flight"),
    ("Vega-C", 48.0, "list", "Launch Library 2 (via everylaunch.space)",
     "https://everylaunch.space/rockets/vega-c", 2026,
     "Tarif indicatif, Arianespace ne publie pas de tarif",
     "Indicative price, Arianespace does not publish a price"),
    ("Vikram-I", 4.5, "estimate", "QuasarPost",
     "https://quasarpost.com/diamonds-and-cab-to-orbit-indias-vikram-1-rocket-launches-a-new-era", 2026,
     "Estimation de presse, tarif non publié", "Press estimate, no published price"),
    ("Vulcan", 110.0, "estimate", "juliensimon/launch-cost-to-leo (CC-BY-4.0)", HF_URL, 2024,
     "Estimation ULA / analystes, ULA ne publie pas de tarif",
     "ULA / analyst estimate, ULA does not publish a price"),
    ("Vulcan VC4L", 110.0, "estimate", "juliensimon/launch-cost-to-leo (CC-BY-4.0)", HF_URL, 2024,
     "Estimation ULA / analystes, ULA ne publie pas de tarif",
     "ULA / analyst estimate, ULA does not publish a price"),
    ("Vulcan VC4S", 110.0, "estimate", "juliensimon/launch-cost-to-leo (CC-BY-4.0)", HF_URL, 2024,
     "Estimation ULA / analystes, ULA ne publie pas de tarif",
     "ULA / analyst estimate, ULA does not publish a price"),
    ("Vulcan VC6L", 110.0, "estimate", "juliensimon/launch-cost-to-leo (CC-BY-4.0)", HF_URL, 2024,
     "Estimation ULA / analystes, ULA ne publie pas de tarif",
     "ULA / analyst estimate, ULA does not publish a price"),
    ("Zhuque-2E Block 2", 25.0, "estimate", "juliensimon/launch-cost-to-leo (CC-BY-4.0)", HF_URL, 2024,
     "Déclarations publiques de LandSpace, référence Zhuque-2",
     "LandSpace public statements, Zhuque-2 reference"),
]


def load_launch_vehicles() -> dict[str, str]:
    with LAUNCHES_PATH.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    families: dict[str, str] = {}
    for row in rows:
        rocket = (row.get("rocket") or "").strip()
        if not rocket:
            continue
        family = (row.get("rocket_family") or "").strip()
        if not family:
            family = FAMILY_FALLBACK.get(rocket, rocket.split()[0] if rocket else "")
        if rocket not in families or (not families[rocket] and family):
            families[rocket] = family
    return families


def load_history() -> dict[str, dict]:
    if not HISTORY_PATH.exists():
        return {}
    grouped: dict[str, list[tuple[float, int]]] = {}
    with HISTORY_PATH.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            name = (row.get("Fusée") or "").strip()
            price = (row.get("Prix M$") or "").strip().replace(",", ".")
            if not name or not price:
                continue
            try:
                value = float(price)
                year = int(float(row.get("Année") or 0))
            except ValueError:
                continue
            if value <= 0:
                continue
            grouped.setdefault(name, []).append((value, year))
    history: dict[str, dict] = {}
    for name, entries in grouped.items():
        prices = [price for price, _ in entries]
        years = [year for _, year in entries if year > 0]
        period = f"{min(years)}-{max(years)}" if years and min(years) != max(years) else str(max(years) or "")
        history[name] = {
            "price": statistics.median(prices),
            "count": len(prices),
            "period": period,
        }
    return history


def main() -> int:
    vehicles = load_launch_vehicles()
    history = load_history()
    rows: dict[str, dict] = {}

    for rocket, family in vehicles.items():
        mapped = HISTORY_VARIANTS.get(rocket)
        history_name = mapped[0] if mapped else rocket
        record = history.get(history_name)
        if record is None:
            continue
        count = record["count"]
        note_fr = mapped[1] if mapped else f"Prix médian sur {count} vol tarifé" if count == 1 else f"Prix médian sur {count} vols tarifés"
        note_en = mapped[2] if mapped else f"Median price over {count} priced flight" if count == 1 else f"Median price over {count} priced flights"
        rows[rocket] = {
            "rocket": rocket,
            "family": family,
            "cost_musd": f"{record['price']:.2f}".rstrip("0").rstrip("."),
            "cost_basis": "history",
            "source": HISTORY_SOURCE,
            "source_url": "",
            "as_of": record["period"],
            "note_fr": note_fr,
            "note_en": note_en,
        }

    for rocket, cost, basis, source, url, as_of, note_fr, note_en in EXTERNAL:
        if rocket not in vehicles:
            # The dataset evolves at every refresh: a vehicle absent from the
            # current window is skipped so the pipeline keeps running.
            print(f"Vehicle absent from the current dataset, skipped: {rocket}")
            continue
        rows[rocket] = {
            "rocket": rocket,
            "family": vehicles[rocket],
            "cost_musd": f"{cost:.2f}".rstrip("0").rstrip("."),
            "cost_basis": basis,
            "source": source,
            "source_url": url,
            "as_of": str(as_of),
            "note_fr": note_fr,
            "note_en": note_en,
        }

    ordered = sorted(rows.values(), key=lambda row: row["rocket"].casefold())
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(ordered)
    print(f"{len(ordered)} vehicle costs written to {OUTPUT_PATH}")
    missing = sorted(set(vehicles) - set(rows))
    print(f"{len(missing)} vehicles without reference cost: {', '.join(missing)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
