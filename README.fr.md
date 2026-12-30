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

Application Streamlit bilingue (français et anglais) de suivi des lancements de missions spatiales en quasi temps réel : calendrier des prochains vols, résultats récents, objectifs des missions et statistiques du secteur du lancement.

[English version](README.md)

## Sommaire

- [Objectifs](#objectifs)
- [Contenu de l'application](#contenu-de-lapplication)
- [Architecture](#architecture)
- [Démonstration en ligne](#démonstration-en-ligne)
- [Installation](#installation)
- [Tableau de bord Power BI](#tableau-de-bord-power-bi)
- [Principes méthodologiques](#principes-méthodologiques)
- [Limites connues](#limites-connues)
- [Licence et crédits](#licence-et-crédits)
- [Auteur](#auteur)

![aperçu](docs/aperçu.png)

## Objectifs

- Suivre le calendrier des prochains lancements et leur état, avec comptes à rebours ;
- Documenter l'objectif de chaque mission, avec son orbite et son opérateur ;
- Mesurer la cadence et la fiabilité récentes des lancements orbitaux ;
- Situer les acteurs du secteur : fournisseurs, pays des sites, complexes de lancement ;
- Estimer les coûts indicatifs par vol des fusées, y compris pour les lancements planifiés.

## Contenu de l'application

| Page | Description |
| --- | --- |
| Vue d'ensemble | Prochain lancement avec compte à rebours à la seconde et rappel navigateur, quatre indicateurs clés (lancements et taux de réussite sur douze mois, fournisseurs actifs, lancements à venir), cadence mensuelle, répartition des statuts et frise des prochains vols planifiés, chaque vol ouvrant sa fiche mission. |
| Calendrier des lancements | Programme complet des vols à venir et résultats récents, avec recherche, filtre par fournisseur et coût indicatif par vol dans le tableau. Cocher une ligne affiche le détail du lancement : fusée, famille, constructeur, type de fournisseur, pas de tir, coût de référence et sa base, source, objectif complet de la mission, et export du vol vers un calendrier personnel. Un lancement sans référence affiche explicitement « Aucun coût de référence ». |
| Missions | Fiche de mission ouverte par recherche directe, avec partage par lien direct, coût de référence et export calendrier, suivi de l'explorateur des cent missions les plus récentes et à venir, avec recherche par texte, type de mission et orbite cible, coût dans chaque fiche et export CSV de la sélection filtrée, coût compris. |
| Sites & acteurs | Fenêtre d'analyse de six, douze ou vingt-quatre mois : lancements par mois, principaux fournisseurs, pays des sites, répartition des statuts, carte mondiale des sites actifs et classement des sites les plus actifs. Choisir un site recentre la carte et affiche sa fiche complète. |
| Fusées | Fenêtre d'analyse de six, douze ou vingt-quatre mois : activité et fiabilité des lanceurs (top 10, familles, tendance mensuelle, nuage vols et réussite en noir et gris), fiche détaillée par fusée (identité, coût de référence, prochains vols, cinq derniers lancements, sites, pas de tir, types de mission et orbites) et section coûts consolidée : couverture des vols planifiés, cumul, coût médian, graphique des coûts planifiés, référentiel des coûts par vol avec base, millésime, source et note, puis tableau de toutes les fusées avec « Aucun coût de référence » pour les fusées non valorisées. |

## Architecture

```
orbit-pulse/
├── .github/workflows/
│   ├── refresh.yml                 Actualisation des données et version
│   └── release.yml                 Version à chaque push sur main
├── .streamlit/config.toml          Thème de l'application
├── app/
│   ├── components.py               Primitives de mise en page
│   ├── charts.py                   Constructeurs Plotly
│   ├── data.py                     Accès au jeu de données et indicateurs
│   ├── exports.py                  Export iCal, CSV et liens de partage
│   ├── i18n.py                     Textes FR/EN et formats locaux
│   ├── theme.py                    Identité visuelle
│   └── pages/                      Cinq pages de l'application
├── app.py                          Point d'entrée Streamlit
├── assets/                         Logo et icône
├── data/
│   ├── launches.csv                Lancements (fenêtre glissante)
│   ├── last_refresh.json           Horodatage de la dernière actualisation
│   ├── translations_fr.json        Objectifs de mission traduits
│   └── vehicle_costs.csv           Coûts indicatifs par fusée (généré)
├── dashboard/
│   ├── MissionsSpatiales.pbix      Tableau de bord Power BI (historique)
│   └── Data/                       Données sources du classeur (historique 1957-2025)
├── docs/                           Captures de l'application
├── scripts/
│   ├── build_vehicle_costs.py      Référentiel des coûts par vol
│   ├── bump_version.py             Incrémentation du numéro de version
│   └── fetch_launches.py           Récupération des données (stdlib)
├── VERSION                         Numéro de version courant
├── requirements.txt
├── README.md
└── README.fr.md
```

## Démonstration en ligne

<a href="https://spaceorbit.streamlit.app" target="_blank"><img src="https://img.shields.io/badge/▶_Live_Demo-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live Demo" /></a> sur Streamlit Community Cloud.

## Installation

Prérequis : Python 3.10 ou ultérieur, Git.

```bash
git clone https://github.com/maxin-dac/missions-spatiales.git
cd missions-spatiales
python -m venv .venv
```

Activer l'environnement virtuel :

```bash
source .venv/bin/activate      Linux et macOS
.venv\Scripts\activate         Windows
```

Installer les dépendances puis démarrer l'application :

```bash
pip install -r requirements.txt
streamlit run app.py
```

L'application s'ouvre à l'adresse affichée dans le terminal, par défaut
`http://localhost:8501`.

Pour régénérer le jeu de données localement :

```bash
python scripts/fetch_launches.py
```

Pour régénérer le référentiel des coûts par vol :

```bash
python scripts/build_vehicle_costs.py
```

## Tableau de bord Power BI

*En français uniquement*

![Aperçu Power BI](<docs/Missions spatiales.png>)

Ce classeur Power BI autonome, livré dans le dossier [`dashboard/`](dashboard/), complète l'application Streamlit par l'analyse historique des lancements de 1957 jusqu'au 24/12/2026, sur cinq pages : vue d'ensemble, taux de réussite, pays et opérateurs, fusées et sites de lancement.

## Principes méthodologiques

- Fenêtre couverte : les douze derniers mois de lancements effectués et les lancements à venir sur une fenêtre glissante de vingt-quatre mois (cent vingt lancements au minimum), afin que la liste ne s'épuise jamais entre deux actualisations.
- Statuts normalisés : Succès, Échec, Échec partiel, En cours, Confirmé, À confirmer, En attente. Les statuts Deployed sont rattachés aux succès.
- Taux de réussite : lancements réussis rapportés aux lancements terminés (succès, échecs et échecs partiels), hors vols à venir.
- Dates exprimées en UTC.
- Export calendrier : chaque lancement dispose d'un fichier iCal dont l'événement couvre la fenêtre de tir annoncée, bornée à vingt quatre heures ; une date non confirmée produit un événement sur la journée plutôt qu'à une heure précise.
- Liens de partage : chaque fiche de mission possède une adresse directe, portée par le paramètre `mission` de la page, reprise telle quelle depuis la barre d'adresse.
- Descriptions de mission : fournies en anglais par l'API. Une traduction française (`data/translations_fr.json`) accompagne les missions du jeu de données initial.
- Coordonnées issues des pas de tir ; un lancement sans coordonnées est exclu de la carte.
- Familles de fusées : la famille fournie par Launch Library 2 est complétée par une table de correspondance lorsque la fusée n'en a pas (par exemple Ceres-2 rattaché à Ceres-1, Gravity-2 à Gravity, Tianlong-3 à Tianlong, Long March 12 à son premier mot).
- Coûts par vol : coût indicatif en millions de dollars courants par lancement, hors options, assurance et charges de mission, affiché dans le Calendrier, les Missions et la fiche fusée. Le cumul des vols planifiés multiplie le coût de référence par le nombre de vols planifiés ; le coût programme du SLS est signalé et exclu du cumul hors SLS. Un lancement ou une fusée sans référence fiable affiche explicitement « Aucun coût de référence » et reste visible dans la couverture.

## Limites connues

- Les horaires et statuts des vols à venir évoluent fréquemment et peuvent différer des données affichées entre deux actualisations.
- Les descriptions de missions sont publiées par les opérateurs et peuvent rester incomplètes.
- L'application ne couvre pas les lancements antérieurs à la fenêtre d'analyse : cette perspective historique relève du tableau de bord Power BI du dossier `dashboard/`.
- Les coûts par vol sont indicatifs et ne constituent pas un devis. Ils varient selon la configuration, le volume et la période, et les lancements planifiés sans référence publique fiable (Maia, Miura 5, Long March 10 et 12, etc.) ne sont pas valorisés.

## Licence et crédits

Le code est distribué sous licence [MIT](LICENSE). Les données sont mises à disposition par The Space Devs via Launch Library 2 (ll.thespacedevs.com) et par le jeu de données public Space Missions pour la partie historique. Les coûts de référence s'appuient sur l'historique interne et sur les sources publiques citées dans l'application, dont Next Spaceflight, Launch Library 2, juliensimon/launch-cost-to-leo (CC-BY-4.0) et NewSpace Index. Power BI est une marque de Microsoft.

## Auteur

Maxime NDACLEU - Data Analyst & BI

<p align="left">
<a href="https://github.com/maxin-dac"><img src="https://img.shields.io/badge/GitHub-maxin--dac-181717?style=flat&logo=github&logoColor=white" alt="GitHub" /></a>
<a href="https://www.linkedin.com/in/maximendacleu"><img src="https://img.shields.io/badge/LinkedIn-maximendacleu-0A66C2?style=flat&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
</p>
