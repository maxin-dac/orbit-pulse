# 🚀 OrbitPulse

<p>
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white&style=flat" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white&style=flat" alt="Streamlit">
  <img src="https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white&style=flat" alt="Pandas">
  <img src="https://img.shields.io/badge/Plotly-3F4F75?logo=plotly&logoColor=white&style=flat" alt="Plotly">
  <img src="https://img.shields.io/badge/Power_BI-F2C811?logo=powerbi&logoColor=black&style=flat" alt="Power BI">
  <img src="https://img.shields.io/badge/DAX-0078D4?style=flat" alt="DAX">
  <img src="https://img.shields.io/badge/CSV-217346?logo=microsoft-excel&logoColor=white&style=flat" alt="CSV">
  <img src="https://img.shields.io/badge/GitHub_Actions-2088FF?logo=githubactions&logoColor=white&style=flat" alt="GitHub Actions">
</p>

Bilingual (French and English) Streamlit application that tracks space mission launches in near real time: upcoming schedule, recent results, mission objectives, and launch-sector statistics.

[Version française](README.fr.md)

## Table of contents

- [Objectives](#objectives)
- [Application content](#application-content)
- [Architecture](#architecture)
- [Live demo](#live-demo)
- [Installation](#installation)
- [Power BI dashboard](#power-bi-dashboard)
- [Methodological principles](#methodological-principles)
- [Known limitations](#known-limitations)
- [License and credits](#license-and-credits)
- [Author](#author)

![overview](docs/overview.png)

## Objectives

- Follow the schedule of upcoming launches and their status, with live countdowns;
- Document the objective of each mission, with its orbit and its provider;
- Measure the recent cadence and reliability of orbital launches;
- Situate the actors of the sector: providers, site countries, launch complexes;
- Estimate indicative per-flight costs of rockets, including planned launches.

## Application content

| Page | Description |
| --- | --- |
| Overview | Next launch with a live countdown to the second and a browser reminder, four key indicators (launches and success rate over twelve months, active providers, upcoming launches), monthly cadence, status distribution and a rail of the next planned flights, each flight opening its mission sheet. |
| Launch calendar | Complete schedule of upcoming flights and recent results, searchable, filterable by provider, with the indicative cost per flight in the table. Selecting a row displays the launch details: rocket, family, manufacturer, provider type, launch pad, reference cost and its basis, source, the full mission objective, and an export of the flight to a personal calendar. A launch without a reference explicitly shows "No reference cost". |
| Missions | A mission sheet opened by direct search, with link sharing, reference cost and calendar export, followed by the explorer of the hundred most recent and upcoming missions, searchable by text, mission type and target orbit, with the cost in each sheet and a CSV export of the filtered selection including the cost. |
| Sites & providers | Analysis window of six, twelve or twenty four months: launches per month, leading providers, site countries, status distribution, world map of active sites and ranking of the most active sites. Picking a site recenters the map and displays its full profile. |
| Rockets | Analysis window of six, twelve or twenty four months: fleet activity and reliability (top 10, families, monthly trend, flights versus success rate scatter in black and grey), detailed rocket sheet (identity, reference cost, upcoming flights, last five launches, sites, launch pads, mission types and orbits) and consolidated cost section: planned-flight coverage, total, median cost, planned cost chart, per-flight cost reference with basis, reference year, source and note, then the table of all rockets with "No reference cost" for unpriced rockets. |

## Architecture

```
orbit-pulse/
├── .github/workflows/
│   ├── refresh.yml                 Data refresh and versioning
│   └── release.yml                 Version on every push to main
├── .streamlit/config.toml          Application theme
├── app/
│   ├── components.py               Layout primitives
│   ├── charts.py                   Plotly builders
│   ├── data.py                     Dataset access and indicators
│   ├── exports.py                  iCal and CSV exports, share links
│   ├── i18n.py                     FR/EN texts and local formats
│   ├── theme.py                    Visual identity
│   └── pages/                      Five application pages
├── app.py                          Streamlit entry point
├── assets/                         Logo and icon
├── data/
│   ├── launches.csv                Launches (rolling window)
│   ├── last_refresh.json           Last refresh timestamp
│   ├── translations_fr.json        Translated mission objectives
│   └── vehicle_costs.csv           Indicative cost per rocket (generated)
├── dashboard/
│   ├── MissionsSpatiales.pbix      Power BI dashboard (historical)
│   └── Data/                       Workbook source data (1957-2025 history)
├── docs/                           Screenshots
├── scripts/
│   ├── build_vehicle_costs.py      Per-flight cost reference
│   ├── bump_version.py             Version increment
│   └── fetch_launches.py           Data retrieval (stdlib)
├── VERSION                         Current version number
├── requirements.txt
├── README.md
└── README.fr.md
```

## Live demo

<a href="https://spaceorbit.streamlit.app" target="_blank"><img src="https://img.shields.io/badge/▶_Live_Demo-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live Demo" /></a> on Streamlit Community Cloud.

## Installation

Prerequisites: Python 3.10 or later, Git.

```bash
git clone https://github.com/maxin-dac/missions-spatiales.git
cd missions-spatiales
python -m venv .venv
```

Activate the virtual environment:

```bash
source .venv/bin/activate      Linux and macOS
.venv\Scripts\activate         Windows
```

Install the dependencies and start the application:

```bash
pip install -r requirements.txt
streamlit run app.py
```

The application opens at the address displayed in the terminal, by default
`http://localhost:8501`.

To regenerate the dataset locally:

```bash
python scripts/fetch_launches.py
```

To regenerate the per-flight cost reference:

```bash
python scripts/build_vehicle_costs.py
```

## Power BI dashboard

*In french only*

![Power BI overview](<docs/Missions spatiales.png>)

This standalone Power BI workbook, shipped in the [`dashboard/`](dashboard/) folder, complements the Streamlit application by providing a historical analysis of launches from 1957 through December 24, 2026, across five pages: an overview, success rates, countries and operators, rockets, and launch sites.

## Methodological principles

- **Coverage window:** the previous twelve months of completed launches and upcoming launches over a rolling twenty-four-month window (at least 120 launches), ensuring that the list never runs out between two refreshes.
- **Normalized statuses:** Success, Failure, Partial failure, In flight, Go for launch, To be confirmed, and On hold. The `Deployed` status is grouped with successful launches.
- **Success rate:** successful launches divided by completed launches (successes, failures, and partial failures), excluding upcoming flights.
- **Dates:** displayed in UTC.
- **Calendar export:** each launch has an iCal file whose event covers the announced launch window, capped at 24 hours. An unconfirmed date produces an all-day event instead of a precise-time event.
- **Share links:** each mission sheet has a direct URL driven by the page's `mission` parameter, copied exactly as it appears in the browser address bar.
- **Mission descriptions:** provided in English by the API. A French translation (`data/translations_fr.json`) accompanies the missions in the initial dataset.
- **Coordinates:** derived from launch pads. A launch without coordinates is excluded from the map.
- **Rocket families:** the family supplied by Launch Library 2 is completed with a mapping table when the rocket has none (for example, Ceres-2 is associated with Ceres-1, Gravity-2 with Gravity, Tianlong-3 with Tianlong, and Long March 12 with its first word).
- **Per-flight costs:** indicative cost in millions of current US dollars per launch, excluding options, insurance, and mission charges. It is displayed in the Calendar, Missions, and rocket detail sheet. The planned-flight total is calculated by multiplying the reference cost by the number of planned flights; the SLS program cost is identified and excluded from the total excluding SLS. A launch or rocket without a reliable reference explicitly displays "No reference cost" and remains included in the coverage.

## Known limitations

- The schedules and statuses of upcoming launches change frequently and may differ from the data displayed between two refreshes.
- Mission descriptions are published by operators and may remain incomplete.
- The application does not cover launches outside the analysis window. Historical coverage is provided by the Power BI dashboard in the `dashboard/` folder.
- Per-flight costs are indicative and do not constitute a quotation. They vary by configuration, volume, and time period. Planned launches without a reliable public reference (Maia, Miura 5, Long March 10 and 12, etc.) are not valued.

## License and credits

The code is released under the [MIT](LICENSE) license. Data is provided by The Space Devs through Launch Library 2 (ll.thespacedevs.com) and by the public Space Missions dataset for the historical part. Reference costs rely on the internal history and on the public sources cited in the application, including Next Spaceflight, Launch Library 2, juliensimon/launch-cost-to-leo (CC-BY-4.0) and NewSpace Index. Power BI is a trademark of Microsoft.

## Author

Maxime NDACLEU - Data Analyst & BI

<p align="left">
<a href="https://github.com/maxin-dac"><img src="https://img.shields.io/badge/GitHub-maxin--dac-181717?style=flat&logo=github&logoColor=white" alt="GitHub" /></a>
<a href="https://www.linkedin.com/in/maximendacleu"><img src="https://img.shields.io/badge/LinkedIn-maximendacleu-0A66C2?style=flat&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
</p>
