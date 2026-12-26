# Deadlock Field Guide

An independent Django companion for Deadlock. The workspace includes an item planner, hero stats, and searchable hero and item libraries.

## Run locally on Windows

From this project folder, using Python 3.12 or another supported Python version:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser. If the virtual environment already exists, skip the first command. Calling its Python directly avoids PowerShell activation restrictions.

## Workspace

- Overview introduces the available tools.
- Item planner lets you select a hero and opposing lineup, filter the hero list, and review the existing recommendations.
- Hero stats uses the wiki snapshot's base health and health growth. Other displayed values are base stats.
- Hero and item libraries include local icons, links to their [Deadlock Wiki](https://deadlock.wiki/) pages, and icon source links.

## Wiki snapshot

`recommender/wiki_catalog.json` records the playable roster, hero tags and abilities, selected base stats, and item categories, tiers, modes, and costs. Icons are cached under `static/recommender/wiki`. Standard, Street Brawl, and seasonal entries are labeled separately. The snapshot is not automatically synchronized with game patches.

Data and icon source pages are linked in the catalog and interface. Game artwork belongs to its respective owners. Review the wiki's file notices before redistributing assets.

To refresh the snapshot from the public wiki API, install the optional import dependency and run the importer. Review the resulting changes before committing.

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-tools.txt
.\.venv\Scripts\python.exe tools/import_deadlock_wiki.py
```

The planner's recommendations in `recommender/counters.py` are transcribed from the supplied [Deadlock Item Builder](https://deadlockitembuilder.com/) cheat sheet dated November 2026. Shared counters are ranked by the number of selected opponents they cover, then by their positions on the sheet. These suggestions are independent of the wiki snapshot and may change with patches. The interface is an independent fan project and is not affiliated with Valve.

## Checks

```powershell
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py test
```

Templates are in `recommender/templates/recommender`. Shared styles and interactions are in `static/recommender`. The local Django development server is intended for previewing the app. Configure production settings before deploying publicly.
