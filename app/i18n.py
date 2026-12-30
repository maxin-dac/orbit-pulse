"""Interface texts in French and English, with locale formatting helpers."""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd
import streamlit as st

# Product name, intentionally language independent (English by design).
APP_NAME = "OrbitPulse"

MONTHS_FR = ["janv.", "févr.", "mars", "avr.", "mai", "juin",
             "juil.", "août", "sept.", "oct.", "nov.", "déc."]
MONTHS_EN = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
             "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

FR = {
    "tagline": "Suivi des lancements orbitaux",
    "nav_overview": "Vue d'ensemble",
    "nav_calendar": "Calendrier des lancements",
    "nav_missions": "Missions",
    "nav_stats": "Sites & acteurs",
    "nav_vehicles": "Fusées",
    "lang_label": "Langue",
    "theme_label": "Thème",
    "theme_light": "Clair",
    "theme_dark": "Sombre",
    "side_nav": "Navigation",
    "side_prefs": "Préférences",
    "nav_short_overview": "Vue d'ensemble",
    "nav_short_calendar": "Calendrier",
    "nav_short_missions": "Missions",
    "nav_short_stats": "Sites & acteurs",
    "nav_short_vehicles": "Fusées",
    "version_label": "Version",
    "freshness": "Données du {when}",
    "freshness_missing": "Jeu de données indisponible",
    "data_missing": "Les données de lancement sont momentanément indisponibles. Rechargez la page dans quelques instants.",
    "no_value": "indisponible",
    "not_provided": "non renseigné",
    "status_success": "Succès",
    "status_failure": "Échec",
    "status_partial": "Échec partiel",
    "status_inflight": "En cours",
    "status_go": "Confirmé",
    "status_tbd": "À confirmer",
    "status_hold": "En attente",
    "ov_title": "Vue d'ensemble",
    "ov_intro": (
        "L'application suit l'activité de lancement orbitale en quasi temps réel : calendrier des prochains vols, comptes à rebours, résultats récents et objectifs des missions."
    ),
    "ov_next": "Prochain lancement",
    "ov_no_upcoming": "Aucun lancement planifié dans les données disponibles.",
    "ov_countdown": "Décollage dans",
    "ov_kpi_launches": "Lancements sur 12 mois",
    "ov_kpi_success": "Taux de réussite (12 mois)",
    "ov_kpi_providers": "Fournisseurs actifs",
    "ov_kpi_upcoming": "Lancements à venir",
    "ov_kpi_upcoming_sub": "sur les 180 prochains jours",
    "ov_cadence": "Cadence mensuelle",
    "ov_cadence_sub": "12 derniers mois",
    "ov_status": "Statuts des lancements",
    "ov_status_sub": "12 derniers mois",
    "ov_list": "Prochains lancements",
    "ov_list_more": "{count} lancements planifiés dans les données",
    "ov_day_24": "Décollage dans moins de 24 heures",
    "ov_day_1": "Décollage imminent",
    "ov_day_sub": "Décollage prévu à {time} UTC depuis {site}",
    "cd_remind": "Me rappeler",
    "cd_remind_armed": "Rappel activé",
    "cd_remind_denied": "Autorisation refusée",
    "cd_remind_unsupported": "Notifications non prises en charge",
    "cd_remind_sent": "Rappel envoyé",
    "cd_notify_title": "Décollage imminent",
    "cd_notify_body": "{name} décolle dans 10 minutes.",
    "add_to_calendar": "Ajouter au calendrier",
    "cal_title": "Calendrier des lancements",
    "cal_subtitle": "Programme à venir et résultats récents, avec le détail des missions et les coûts indicatifs.",
    "cal_period": "Période",
    "cal_tab_upcoming": "À venir",
    "cal_tab_previous": "Résultats récents",
    "cal_search": "Rechercher",
    "cal_search_ph": "Nom, fusée, fournisseur ou site",
    "cal_provider": "Fournisseur",
    "cal_all": "Tous les fournisseurs",
    "col_date": "Date UTC",
    "col_countdown": "Compte à rebours",
    "col_name": "Lancement",
    "col_rocket": "Fusée",
    "col_provider": "Fournisseur",
    "col_site": "Site",
    "col_status": "Statut",
    "col_cost": "Coût indicatif",
    "cal_hint": "Cocher une ligne du tableau pour afficher le détail du lancement.",
    "cal_detail": "Détail du lancement",
    "cal_objective": "Objectif de la mission",
    "cal_no_description": "Aucune description de mission fournie pour ce vol.",
    "cal_type": "Type de mission",
    "cal_manufacturer": "Constructeur",
    "cal_pad": "Pas de tir",
    "cal_country": "Pays du site",
    "cal_provider_type": "Type de fournisseur",
    "cal_designator": "Désignation",
    "cal_family": "Famille de fusée",
    "cal_no_rows": "Aucun lancement ne correspond aux filtres.",
    "ms_title": "Missions",
    "ms_subtitle": "Objectifs et charges utiles des vols récents et à venir.",
    "ms_search": "Rechercher une mission",
    "ms_search_ph": "Mission, description ou orbite",
    "ms_type": "Type de mission",
    "ms_orbit": "Orbite cible",
    "ms_all": "Tous",
    "ms_count": "{count} missions affichées",
    "ms_empty": "Aucune mission ne correspond aux filtres.",
    "ms_limit": "Les {count} missions les plus récentes sont affichées.",
    "ms_open": "Ouvrir une mission",
    "ms_detail": "Détail de la mission",
    "ms_col_mission": "Mission",
    "ms_export": "Exporter en CSV",
    "share_link": "Copier le lien",
    "link_copied": "Lien copié",
    "st_title": "Sites & acteurs",
    "st_subtitle": "Cadence, fournisseurs et géographie des lancements récents.",
    "st_window": "Fenêtre d'analyse",
    "st_w6": "6 derniers mois",
    "st_w12": "12 derniers mois",
    "st_w24": "24 derniers mois",
    "st_kpi_total": "Lancements dans la fenêtre",
    "st_kpi_success": "Taux de réussite",
    "st_kpi_providers": "Fournisseurs distincts",
    "st_kpi_sites": "Sites distincts",
    "st_cadence": "Lancements par mois",
    "st_providers": "Principaux fournisseurs",
    "st_countries": "Pays des sites de lancement",
    "st_status": "Statuts des lancements",
    "st_map": "Répartition géographique des sites",
    "st_map_sub": "Un point par site actif, taille proportionnelle au nombre de lancements",
    "st_sites": "Sites les plus actifs",
    "st_launches": "Lancements",
    "st_empty": "Aucune donnée dans la fenêtre sélectionnée.",
    "st_site_pick": "Explorer un site",
    "st_site_all": "Tous les sites",
    "st_site_share": "Part de la fenêtre",
    "st_site_upcoming": "Vols planifiés",
    "st_site_rockets": "Fusées principales",
    "st_site_recent": "Derniers vols",
    "st_site_next": "Prochains vols",
    "veh_title": "Fusées",
    "veh_subtitle": "Flotte de fusées, fiabilité et coûts indicatifs par vol, y compris pour les lancements planifiés.",
    "veh_window": "Fenêtre d'analyse",
    "veh_other": "Autres",
    "veh_center": "vols",
    "veh_window_caption": "Les vols planifiés couvrent tout l'horizon disponible ; les coûts sont exprimés en dollars courants.",
    "veh_kpi_active": "Fusées actives",
    "veh_kpi_active_sub": "sur {count} lancements",
    "veh_kpi_family": "Famille dominante",
    "veh_kpi_family_sub": "{count} vols · {share}",
    "veh_kpi_vehicle": "Fusée la plus active",
    "veh_kpi_vehicle_sub": "{count} vols",
    "veh_kpi_success": "Réussite du parc",
    "veh_kpi_success_sub": "{count} vols terminés",
    "veh_top": "Top 10 fusées par vols",
    "veh_top_sub": "Vols dans la fenêtre",
    "veh_families": "Répartition par famille",
    "veh_families_sub": "Part des vols dans la fenêtre",
    "veh_trend": "Activité mensuelle par famille",
    "veh_trend_sub": "Cinq premières familles et autres",
    "veh_scatter": "Vols et taux de réussite",
    "veh_scatter_sub": "Un point par fusée ; réussite sur les vols terminés ; en gris, au moins un échec",
    "veh_scatter_x": "Vols dans la fenêtre (échelle log)",
    "veh_scatter_y": "Taux de réussite",
    "veh_hover_flights": "{count} vols",
    "veh_hover_failures": "{count} échec(s)",
    "veh_sheet": "Fiche fusée",
    "veh_pick": "Explorer une fusée",
    "veh_fact_operator": "Opérateur",
    "veh_fact_country": "Pays",
    "veh_fact_flights": "Vols sur la fenêtre",
    "veh_fact_success": "Taux de réussite (fenêtre)",
    "veh_fact_last": "Dernier vol",
    "veh_fact_next": "Prochain vol planifié",
    "veh_fact_upcoming": "Vols planifiés",
    "veh_fact_sites": "Sites principaux",
    "veh_fact_pads": "Pas de tir principaux",
    "veh_fact_missions": "Types de missions",
    "veh_fact_orbits": "Orbites ciblées",
    "veh_upcoming": "Prochains vols",
    "veh_recent": "Cinq derniers lancements",
    "veh_no_upcoming": "Aucun vol planifié pour cette fusée.",
    "veh_no_recent": "Aucun vol passé pour cette fusée.",
    "veh_no_planned": "Aucun vol planifié",
    "veh_scope_planned": "Aucun vol passé dans la fenêtre : répartition sur les vols planifiés.",
    "veh_no_dist": "Aucune donnée sur la période.",
    "veh_cost_block": "Coût de référence",
    "veh_cost_launch": "Coût indicatif par vol",
    "veh_cost_basis": "Base",
    "veh_cost_planned": "Coût des vols planifiés",
    "veh_cost_source": "Source",
    "veh_cost_source_link": "Consulter la source",
    "veh_cost_missing": "Aucun coût de référence",
    "veh_cost_missing_note": "Aucune référence publique ou interne fiable pour cette fusée.",
    "veh_cost_basis_history": "Historique interne",
    "veh_cost_basis_list": "Tarif catalogue",
    "veh_cost_basis_estimate": "Estimation",
    "veh_cost_basis_target": "Objectif annoncé",
    "veh_cost_basis_program": "Coût programme",
    "veh_costs_title": "Coûts par vol et couverture des lancements futurs",
    "veh_costs_intro": "Vue consolidée de la flotte : coût indicatif par lancement en millions de dollars, à partir de tarifs catalogue, d'objectifs annoncés, d'estimations et de l'historique interne. Le coût de chaque vol est repris dans le Calendrier et les Missions. Hors options, assurance et charges de mission.",
    "veh_cost_kpi_covered": "Vols planifiés valorisés",
    "veh_cost_kpi_covered_sub": "{pct} · {count} vols sans référence",
    "veh_cost_kpi_total": "Coût cumulé indicatif",
    "veh_cost_kpi_total_sub": "Hors SLS : {value}",
    "veh_cost_kpi_vehicles": "Fusées valorisées",
    "veh_cost_kpi_vehicles_sub": "{priced} des {planned} fusées avec vols planifiés",
    "veh_cost_kpi_median": "Coût médian par vol",
    "veh_cost_kpi_median_sub": "parmi les {count} fusées valorisées",
    "veh_cost_chart": "Coût indicatif des vols planifiés",
    "veh_cost_chart_sub": "Top 10 des fusées, prix de référence multiplié par le nombre de vols planifiés ; en gris, le SLS, valorisé à son coût programme.",
    "veh_cost_chart_x": "Millions de dollars (échelle log)",
    "veh_cost_hover": "{count} vols planifiés : {cost}",
    "veh_cost_unpriced": "Fusées planifiées sans coût de référence",
    "veh_cost_unpriced_sub": "Ces {count} vols ne sont pas inclus dans le cumul.",
    "veh_cost_unpriced_none": "Toutes les fusées planifiées disposent d'une référence.",
    "veh_cost_unpriced_count": "{count} vols planifiés",
    "veh_cost_unpriced_item": "Aucun coût de référence · {count} vols planifiés",
    "veh_cost_table": "Référentiel des coûts par vol",
    "veh_cost_table_sub": "Montants en millions de dollars américains. Triez les colonnes pour comparer les tarifs, les bases et les sources ; les liens ouvrent la source d'origine.",
    "veh_cost_sources_note": "Sources : historique interne, Next Spaceflight, Launch Library 2 via everylaunch.space, compilation ouverte juliensimon/launch-cost-to-leo (CC-BY-4.0), déclarations de constructeurs et presse spécialisée.",
    "veh_col_vehicle": "Fusée",
    "veh_col_family": "Famille",
    "veh_col_cost": "Coût par vol",
    "veh_col_planned_cost": "Coût planifié",
    "veh_col_planned": "Vols planifiés",
    "veh_col_basis": "Base",
    "veh_col_source": "Source",
    "veh_col_asof": "Millésime",
    "veh_col_note": "Note",
    "veh_col_link": "Lien",
    "veh_link_open": "Ouvrir",
    "veh_col_flights": "Vols",
    "veh_col_success": "Réussite (%)",
    "veh_col_last": "Dernier vol",
    "veh_col_next": "Prochain vol",
    "veh_col_country": "Pays",
    "veh_col_operator": "Opérateur",
    "veh_table": "Toutes les fusées",
    "veh_table_sub": "Montants en millions de dollars américains. Triez les colonnes pour comparer l'activité, la fiabilité et les coûts ; les vols planifiés couvrent tout l'horizon disponible.",
    "veh_table_empty": "Aucune fusée dans les données disponibles.",
}

EN = {
    "tagline": "Orbital launch tracking",
    "nav_overview": "Overview",
    "nav_calendar": "Launch calendar",
    "nav_missions": "Missions",
    "nav_stats": "Sites & providers",
    "nav_vehicles": "Rockets",
    "lang_label": "Language",
    "theme_label": "Theme",
    "theme_light": "Light",
    "theme_dark": "Dark",
    "side_nav": "Navigation",
    "side_prefs": "Preferences",
    "nav_short_overview": "Overview",
    "nav_short_calendar": "Calendar",
    "nav_short_missions": "Missions",
    "nav_short_stats": "Sites & providers",
    "nav_short_vehicles": "Rockets",
    "version_label": "Version",
    "freshness": "Data as of {when}",
    "freshness_missing": "Dataset unavailable",
    "data_missing": "Launch data is temporarily unavailable. Please reload the page in a moment.",
    "no_value": "not available",
    "not_provided": "not provided",
    "status_success": "Success",
    "status_failure": "Failure",
    "status_partial": "Partial failure",
    "status_inflight": "In flight",
    "status_go": "Go for launch",
    "status_tbd": "To be confirmed",
    "status_hold": "On hold",
    "ov_title": "Overview",
    "ov_intro": (
        "The application tracks orbital launch activity in near real time: schedule of upcoming flights, countdowns, recent results and mission objectives."
    ),
    "ov_next": "Next launch",
    "ov_no_upcoming": "No planned launch in the available data.",
    "ov_countdown": "Lift off in",
    "ov_kpi_launches": "Launches over 12 months",
    "ov_kpi_success": "Success rate (12 months)",
    "ov_kpi_providers": "Active providers",
    "ov_kpi_upcoming": "Upcoming launches",
    "ov_kpi_upcoming_sub": "over the next 180 days",
    "ov_cadence": "Monthly cadence",
    "ov_cadence_sub": "last 12 months",
    "ov_status": "Launch statuses",
    "ov_status_sub": "last 12 months",
    "ov_list": "Upcoming launches",
    "ov_list_more": "{count} planned launches in the data",
    "ov_day_24": "Lift off in less than 24 hours",
    "ov_day_1": "Lift off imminent",
    "ov_day_sub": "Lift off scheduled at {time} UTC from {site}",
    "cd_remind": "Remind me",
    "cd_remind_armed": "Reminder set",
    "cd_remind_denied": "Permission denied",
    "cd_remind_unsupported": "Notifications not supported",
    "cd_remind_sent": "Reminder sent",
    "cd_notify_title": "Lift off imminent",
    "cd_notify_body": "{name} lifts off in 10 minutes.",
    "add_to_calendar": "Add to calendar",
    "cal_title": "Launch calendar",
    "cal_subtitle": "Upcoming schedule and recent results, with mission details and indicative costs.",
    "cal_period": "Period",
    "cal_tab_upcoming": "Upcoming",
    "cal_tab_previous": "Recent results",
    "cal_search": "Search",
    "cal_search_ph": "Name, rocket, provider or site",
    "cal_provider": "Provider",
    "cal_all": "All providers",
    "col_date": "Date UTC",
    "col_countdown": "Countdown",
    "col_name": "Launch",
    "col_rocket": "Rocket",
    "col_provider": "Provider",
    "col_site": "Site",
    "col_status": "Status",
    "col_cost": "Indicative cost",
    "cal_hint": "Tick a row in the table to display launch details.",
    "cal_detail": "Launch details",
    "cal_objective": "Mission objective",
    "cal_no_description": "No mission description provided for this flight.",
    "cal_type": "Mission type",
    "cal_manufacturer": "Manufacturer",
    "cal_pad": "Launch pad",
    "cal_country": "Site country",
    "cal_provider_type": "Provider type",
    "cal_designator": "Designation",
    "cal_family": "Rocket family",
    "cal_no_rows": "No launch matches the filters.",
    "ms_title": "Missions",
    "ms_subtitle": "Objectives and payloads of recent and upcoming flights.",
    "ms_search": "Search a mission",
    "ms_search_ph": "Mission, description or orbit",
    "ms_type": "Mission type",
    "ms_orbit": "Target orbit",
    "ms_all": "All",
    "ms_count": "{count} missions shown",
    "ms_empty": "No mission matches the filters.",
    "ms_limit": "The {count} most recent missions are shown.",
    "ms_open": "Open a mission",
    "ms_detail": "Mission details",
    "ms_col_mission": "Mission",
    "ms_export": "Export as CSV",
    "share_link": "Copy link",
    "link_copied": "Link copied",
    "st_title": "Sites & providers",
    "st_subtitle": "Cadence, providers and geography of recent launches.",
    "st_window": "Analysis window",
    "st_w6": "Last 6 months",
    "st_w12": "Last 12 months",
    "st_w24": "Last 24 months",
    "st_kpi_total": "Launches in window",
    "st_kpi_success": "Success rate",
    "st_kpi_providers": "Distinct providers",
    "st_kpi_sites": "Distinct sites",
    "st_cadence": "Launches per month",
    "st_providers": "Leading providers",
    "st_countries": "Launch site countries",
    "st_status": "Launch statuses",
    "st_map": "Geographic distribution of sites",
    "st_map_sub": "One marker per active site, sized by launch count",
    "st_sites": "Most active sites",
    "st_launches": "Launches",
    "st_empty": "No data in the selected window.",
    "st_site_pick": "Explore a site",
    "st_site_all": "All sites",
    "st_site_share": "Window share",
    "st_site_upcoming": "Planned flights",
    "st_site_rockets": "Main rockets",
    "st_site_recent": "Recent flights",
    "st_site_next": "Next flights",
    "veh_title": "Rockets",
    "veh_subtitle": "Rocket fleet, reliability and indicative per-flight costs, including planned launches.",
    "veh_window": "Analysis window",
    "veh_other": "Others",
    "veh_center": "flights",
    "veh_window_caption": "Planned flights cover the full available horizon; costs are expressed in current US dollars.",
    "veh_kpi_active": "Active rockets",
    "veh_kpi_active_sub": "across {count} launches",
    "veh_kpi_family": "Leading family",
    "veh_kpi_family_sub": "{count} flights · {share}",
    "veh_kpi_vehicle": "Most active rocket",
    "veh_kpi_vehicle_sub": "{count} flights",
    "veh_kpi_success": "Fleet success rate",
    "veh_kpi_success_sub": "{count} completed flights",
    "veh_top": "Top 10 rockets by flights",
    "veh_top_sub": "Flights in the window",
    "veh_families": "Split by family",
    "veh_families_sub": "Share of flights in the window",
    "veh_trend": "Monthly activity by family",
    "veh_trend_sub": "Top five families and others",
    "veh_scatter": "Flights and success rate",
    "veh_scatter_sub": "One point per rocket; success rate over completed flights; grey markers had at least one failure",
    "veh_scatter_x": "Flights in the window (log scale)",
    "veh_scatter_y": "Success rate",
    "veh_hover_flights": "{count} flights",
    "veh_hover_failures": "{count} failure(s)",
    "veh_sheet": "Rocket sheet",
    "veh_pick": "Explore a rocket",
    "veh_fact_operator": "Operator",
    "veh_fact_country": "Country",
    "veh_fact_flights": "Flights in window",
    "veh_fact_success": "Success rate (window)",
    "veh_fact_last": "Last launch",
    "veh_fact_next": "Next planned launch",
    "veh_fact_upcoming": "Planned flights",
    "veh_fact_sites": "Main sites",
    "veh_fact_pads": "Main launch pads",
    "veh_fact_missions": "Mission types",
    "veh_fact_orbits": "Target orbits",
    "veh_upcoming": "Upcoming flights",
    "veh_recent": "Last five launches",
    "veh_no_upcoming": "No planned flight for this rocket.",
    "veh_no_recent": "No past flight for this rocket.",
    "veh_no_planned": "No planned flight",
    "veh_scope_planned": "No past flight in the window: split over planned flights.",
    "veh_no_dist": "No data for the period.",
    "veh_cost_block": "Reference cost",
    "veh_cost_launch": "Indicative cost per launch",
    "veh_cost_basis": "Basis",
    "veh_cost_planned": "Cost of planned flights",
    "veh_cost_source": "Source",
    "veh_cost_source_link": "View source",
    "veh_cost_missing": "No reference cost",
    "veh_cost_missing_note": "No reliable public or internal reference for this rocket.",
    "veh_cost_basis_history": "Internal history",
    "veh_cost_basis_list": "List price",
    "veh_cost_basis_estimate": "Estimate",
    "veh_cost_basis_target": "Stated target",
    "veh_cost_basis_program": "Program cost",
    "veh_costs_title": "Per-flight costs and coverage of future launches",
    "veh_costs_intro": "Fleet-wide view: indicative cost per launch in millions of US dollars, from list prices, stated targets, estimates and internal history. Each flight cost is also shown in the Calendar and Missions. Excludes options, insurance and mission charges.",
    "veh_cost_kpi_covered": "Priced planned flights",
    "veh_cost_kpi_covered_sub": "{pct} · {count} flights without reference",
    "veh_cost_kpi_total": "Indicative cumulative cost",
    "veh_cost_kpi_total_sub": "Excluding SLS: {value}",
    "veh_cost_kpi_vehicles": "Priced rockets",
    "veh_cost_kpi_vehicles_sub": "{priced} of {planned} rockets with planned flights",
    "veh_cost_kpi_median": "Median cost per flight",
    "veh_cost_kpi_median_sub": "across {count} priced rockets",
    "veh_cost_chart": "Indicative cost of planned flights",
    "veh_cost_chart_sub": "Top 10 rockets, reference price times the number of planned flights; SLS is shown in grey at its program cost.",
    "veh_cost_chart_x": "Millions of US dollars (log scale)",
    "veh_cost_hover": "{count} planned flights: {cost}",
    "veh_cost_unpriced": "Planned rockets without a reference cost",
    "veh_cost_unpriced_sub": "These {count} flights are not included in the total.",
    "veh_cost_unpriced_none": "Every planned rocket has a reference cost.",
    "veh_cost_unpriced_count": "{count} planned flights",
    "veh_cost_unpriced_item": "No reference cost · {count} planned flights",
    "veh_cost_table": "Per-flight cost reference",
    "veh_cost_table_sub": "Amounts in millions of US dollars. Sort columns to compare prices, bases and sources; links open the original source.",
    "veh_cost_sources_note": "Sources: internal history, Next Spaceflight, Launch Library 2 via everylaunch.space, open compilation juliensimon/launch-cost-to-leo (CC-BY-4.0), manufacturer statements and trade press.",
    "veh_col_vehicle": "Rocket",
    "veh_col_family": "Family",
    "veh_col_cost": "Cost per flight",
    "veh_col_planned_cost": "Planned cost",
    "veh_col_planned": "Planned flights",
    "veh_col_basis": "Basis",
    "veh_col_source": "Source",
    "veh_col_asof": "Reference year",
    "veh_col_note": "Note",
    "veh_col_link": "Link",
    "veh_link_open": "Open",
    "veh_col_flights": "Flights",
    "veh_col_success": "Success rate (%)",
    "veh_col_last": "Last launch",
    "veh_col_next": "Next launch",
    "veh_col_country": "Country",
    "veh_col_operator": "Operator",
    "veh_table": "All rockets",
    "veh_table_sub": "Amounts in millions of US dollars. Sort columns to compare activity, reliability and costs; planned flights cover the full available horizon.",
    "veh_table_empty": "No rocket in the available data.",
}

STRINGS = {"fr": FR, "en": EN}

COUNTRIES_FR = {
    "Australia": "Australie",
    "Brazil": "Brésil",
    "China": "Chine",
    "French Guiana": "Guyane française",
    "India": "Inde",
    "Japan": "Japon",
    "Kazakhstan": "Kazakhstan",
    "Marshall Islands": "Îles Marshall",
    "New Zealand": "Nouvelle-Zélande",
    "Norway": "Norvège",
    "Russia": "Russie",
    "South Korea": "Corée du Sud",
    "United Kingdom": "Royaume-Uni",
    "United States of America": "États-Unis",
}

ORBITS_FR = {
    "Elliptical Orbit": "Orbite elliptique",
    "Geostationary Orbit": "Orbite géostationnaire",
    "Geostationary Transfer Orbit": "Orbite de transfert géostationnaire",
    "Heliocentric N/A": "Orbite héliocentrique",
    "Low Earth Orbit": "Orbite terrestre basse",
    "Lunar Orbit": "Orbite lunaire",
    "Lunar flyby": "Survol lunaire",
    "Mars Orbit": "Orbite martienne",
    "Medium Earth Orbit": "Orbite terrestre moyenne",
    "Polar Orbit": "Orbite polaire",
    "Suborbital": "Suborbital",
    "Sun-Earth L2": "Point de Lagrange Soleil-Terre L2",
    "Sun-Synchronous Orbit": "Orbite héliosynchrone",
    "Unknown": "Inconnue",
}

MISSION_TYPES_FR = {
    "Astrophysics": "Astrophysique",
    "Communications": "Communications",
    "Dedicated Rideshare": "Transport mutualisé",
    "Earth Science": "Sciences de la Terre",
    "Government/Top Secret": "Gouvernemental / Top secret",
    "Heliophysics": "Héliophysique",
    "Human Exploration": "Exploration habitée",
    "Lunar Exploration": "Exploration lunaire",
    "Mission Extension": "Prolongation de mission",
    "Navigation": "Navigation",
    "Planetary Science": "Science planétaire",
    "Resupply": "Ravitaillement",
    "Robotic Exploration": "Exploration robotique",
    "Space Situational Awareness": "Surveillance de l'environnement spatial",
    "Technology": "Technologie",
    "Test Flight": "Vol d'essai",
    "Tourism": "Tourisme",
}

PROVIDER_TYPES_FR = {
    "Commercial": "Commercial",
    "Government": "Gouvernemental",
    "Private": "Privé",
}

COST_BASES_FR = {
    "history": "Historique interne",
    "list": "Tarif catalogue",
    "estimate": "Estimation",
    "target": "Objectif annoncé",
    "program": "Coût programme",
}

COST_BASES_EN = {
    "history": "Internal history",
    "list": "List price",
    "estimate": "Estimate",
    "target": "Stated target",
    "program": "Program cost",
}

COST_SOURCES_FR = {
    "Internal history": "Historique interne",
}


def _localized(mapping: dict, value, lang: str) -> str:
    if value is None or value != value:
        return ""
    text = str(value).strip()
    if lang == "fr":
        return mapping.get(text, text)
    return text


def country_label(value, lang: str) -> str:
    return _localized(COUNTRIES_FR, value, lang)


def orbit_label(value, lang: str) -> str:
    return _localized(ORBITS_FR, value, lang)


def mission_type_label(value, lang: str) -> str:
    return _localized(MISSION_TYPES_FR, value, lang)


def provider_type_label(value, lang: str) -> str:
    return _localized(PROVIDER_TYPES_FR, value, lang)


def _label(mapping: dict, value) -> str:
    if value is None or value != value:
        return ""
    text = str(value).strip()
    return mapping.get(text, text)


def cost_basis_label(value, lang: str) -> str:
    mapping = COST_BASES_FR if lang == "fr" else COST_BASES_EN
    return _label(mapping, value)


def source_label(value, lang: str) -> str:
    if value is None or value != value:
        return ""
    if lang == "fr":
        return _label(COST_SOURCES_FR, value)
    return str(value).strip()


def t(lang: str, key: str, **kwargs) -> str:
    """Return the translated text for a key, with optional named placeholders."""
    table = STRINGS.get(lang, FR)
    text = table.get(key) or FR.get(key) or key
    if kwargs:
        return text.format(**kwargs)
    return text


def get_lang() -> str:
    """Initialise and return the active language code (switch rendered by the sidebar)."""
    if "lang" not in st.session_state:
        st.session_state.lang = "fr"
    return st.session_state.lang


def current_lang() -> str:
    """Return the active language code without rendering the switch."""
    return st.session_state.get("lang", "fr")


def status_key(abbrev: str) -> str:
    mapping = {
        "Success": "status_success",
        "Deployed": "status_success",
        "Failure": "status_failure",
        "Partial Failure": "status_partial",
        "In Flight": "status_inflight",
        "Go": "status_go",
        "Countdown": "status_go",
        "TBD": "status_tbd",
        "TBC": "status_tbd",
        "Hold": "status_hold",
        "On Hold": "status_hold",
    }
    return mapping.get(abbrev, "")


def status_label(abbrev: str, lang: str) -> str:
    key = status_key(abbrev)
    return t(lang, key) if key else (abbrev or "")


def fmt_int(value: int, lang: str) -> str:
    text = f"{int(value):,}"
    if lang == "fr":
        return text.replace(",", "\u00a0")
    return text


def fmt_pct(value: float | None, lang: str) -> str:
    if value is None:
        return t(lang, "no_value")
    percent = value * 100
    if lang == "fr":
        return f"{percent:.1f} %".replace(".", ",")
    return f"{percent:.1f}%"


def fmt_musd(value: float | None, lang: str, digits: int | None = None) -> str:
    if value is None or value != value:
        return t(lang, "no_value")
    if digits is None:
        text = f"{float(value):.2f}".rstrip("0").rstrip(".")
    else:
        text = f"{float(value):.{digits}f}"
    sign = ""
    if text.startswith("-"):
        sign, text = "-", text[1:]
    integer, _, decimal = text.partition(".")
    grouped = f"{int(integer):,}"
    if lang == "fr":
        grouped = grouped.replace(",", "\u00a0")
        number = f"{grouped},{decimal}" if decimal else grouped
    else:
        number = f"{grouped}.{decimal}" if decimal else grouped
    return f"{sign}{number} M$"


def fmt_date(value: pd.Timestamp | datetime, lang: str) -> str:
    if lang == "fr":
        return f"{value.day:02d}/{value.month:02d}/{value.year}"
    return f"{MONTHS_EN[value.month - 1]} {value.day}, {value.year}"


def fmt_datetime(value: pd.Timestamp | datetime, lang: str) -> str:
    time_part = f"{value.hour:02d}:{value.minute:02d}"
    return f"{fmt_date(value, lang)} {time_part}"


def month_label(value: pd.Timestamp | datetime, lang: str) -> str:
    if lang == "fr":
        return f"{MONTHS_FR[value.month - 1]} {value.year}"
    return f"{MONTHS_EN[value.month - 1]} {value.year}"


def countdown(seconds: float, lang: str) -> str:
    if seconds is None or seconds <= 0:
        return "0"
    days, remainder = divmod(int(seconds), 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes = remainder // 60
    if lang == "fr":
        if days:
            return f"{days} j {hours} h {minutes:02d} min"
        return f"{hours} h {minutes:02d} min"
    if days:
        return f"{days}d {hours}h {minutes:02d}m"
    return f"{hours}h {minutes:02d}m"


def countdown_short(seconds: float, lang: str) -> str:
    """Compact countdown for table cells: days only beyond one month."""
    if seconds is None or seconds <= 0:
        return "0"
    days, remainder = divmod(int(seconds), 86400)
    hours = remainder // 3600
    if lang == "fr":
        if days >= 30:
            return f"{days} j"
        if days:
            return f"{days} j {hours} h"
        return f"{hours} h {(remainder % 3600) // 60:02d} min"
    if days >= 30:
        return f"{days}d"
    if days:
        return f"{days}d {hours}h"
    return f"{hours}h {(remainder % 3600) // 60:02d}m"


def countdown_units(lang: str) -> dict:
    """Unit labels for the live countdown component."""
    if lang == "fr":
        return {"day": " j ", "hour": " h ", "minute": " min ", "second": " s"}
    return {"day": "d ", "hour": "h ", "minute": "m", "second": "s"}


def freshness_text(meta: dict | None, lang: str) -> str | None:
    if not meta or not meta.get("fetched_at"):
        return None
    stamp = datetime.strptime(meta["fetched_at"], "%Y-%m-%dT%H:%M:%SZ").replace(
        tzinfo=timezone.utc
    )
    return t(lang, "freshness", when=f"{fmt_datetime(stamp, lang)} UTC")
