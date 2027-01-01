"""Refresh the local reference catalog from the public Deadlock Wiki API."""
import json
import re
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote, urlencode
from urllib.request import Request, urlopen

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "static/recommender/wiki"
CATALOG = ROOT / "recommender/wiki_catalog.json"
HERO_ICON_OVERRIDES = {
    "celeste": "celeste-portrait.png",
    "venator": "venator-portrait.png",
}
API = "https://deadlock.wiki/api.php"
HEADERS = {"User-Agent": "DeadlockFieldGuide/1.0 (personal reference project)"}


def fetch(url):
    for attempt in range(4):
        try:
            with urlopen(Request(url, headers=HEADERS), timeout=60) as response:
                return response.read()
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2 ** attempt)


def api(**params):
    params.update(format="json", formatversion=2)
    return json.loads(fetch(API + "?" + urlencode(params)))


def page(title):
    result = api(action="parse", page=title, prop="text")
    return BeautifulSoup(result["parse"]["text"], "html.parser")


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.casefold()).strip("-")


def file_name(image):
    return unquote(image["resource"].split("File:", 1)[1])


def numeric(text):
    values = re.findall(r"[+-]?\d+(?:\.\d+)?", text)
    return [float(value) if "." in value else int(value) for value in values]


def hero_stats(soup):
    table = soup.select_one("table.wikitable")
    rows = table.select("tr")
    headers = [cell.get_text(" ", strip=True) for cell in rows[0].find_all(["th", "td"], recursive=False)]
    fields = {
        "Max Health": "health", "Health Regen": "health_regen",
        "Move Speed (m/s)": "move_speed", "Sprint Speed (m)": "sprint_speed",
        "Stamina": "stamina",
    }
    result = {}
    for row in rows[1:]:
        cells = row.find_all(["th", "td"], recursive=False)
        if len(cells) != len(headers):
            continue
        name = cells[0].get_text(" ", strip=True)
        stats = {}
        for header, key in fields.items():
            if header not in headers:
                continue
            values = numeric(cells[headers.index(header)].get_text(" ", strip=True))
            if values:
                stats[key] = values[0]
                if key == "health" and len(values) > 1:
                    stats["health_growth"] = values[1]
        if stats:
            result[slug(name)] = stats
    return result


def image_urls(files):
    result = {}
    for start in range(0, len(files), 40):
        batch = files[start:start + 40]
        data = api(action="query", prop="imageinfo", iiprop="url", redirects=1,
                   titles="|".join("File:" + name for name in batch))["query"]
        normalize = lambda name: name.replace("_", " ").casefold()
        pages = {normalize(p["title"][5:]): p["imageinfo"][0]["url"]
                 for p in data["pages"] if p.get("imageinfo")}
        aliases = {}
        for entry in data.get("normalized", []) + data.get("redirects", []):
            aliases[normalize(entry["from"][5:])] = normalize(entry["to"][5:])
        for name in batch:
            key = normalize(name)
            for _ in range(5):
                if key not in aliases:
                    break
                key = aliases[key]
            if key not in pages:
                raise ValueError("Missing wiki image: " + name)
            result[name] = pages[key]
        time.sleep(.15)
    return result


def main():
    heroes_page = page("Heroes")
    items_page = page("Items")
    stats = hero_stats(page("Hero Comparison Table"))
    heroes, items, files = [], [], {}
    for card in heroes_page.select(".heronav-grid .HeroCard"):
        name = card.select_one(".hero-link-wrapper")["data-hero-name"]
        icon = name.replace(" ", "_") + ".png"
        link = card.select_one(".hero-link-wrapper a")["href"]
        record = {"name": name, "id": slug(name), "wiki_url": link}
        heroes.append(record)
        files[("heroes", slug(name))] = icon

    roster = {}
    for card in heroes_page.select(".hero-roster-card"):
        name = card.select_one(".HeroRosterCard a").get("title")
        tags = [x.get_text(strip=True) for x in card.select(".infobox-h-herotag-text")]
        abilities = [unquote(a["href"].split("#", 1)[1]).replace("_", " ")
                     for a in card.select(".hero-roster-abilities a[href*='#']")]
        roster[slug(name)] = {"tags": tags, "abilities": abilities}
    for hero in heroes:
        hero.update(roster.get(hero["id"], {"tags": [], "abilities": []}))
        hero["stats"] = stats.get(hero["id"], {})

    containers = items_page.select(".itemnav-type-container")
    # The next three containers repeat the same items under internal names.
    for index in (0, 1, 2, 6, 7, 8):
        category = ("Weapon", "Spirit", "Vitality")[(index if index < 3 else index - 6)]
        for row in containers[index].select(".itemnav-tier-row"):
            cost_label = row.select_one(".itemnav-soul").get_text(strip=True)
            festive = index >= 6
            legendary = cost_label == "Legendary"
            tier = int(cost_label.split()[-1]) if festive else (
                5 if legendary else {"800": 1, "1600": 2, "3200": 3, "6400": 4}[cost_label])
            mode = "Festive" if festive else "Street Brawl" if legendary else "Standard"
            for entry in row.select(".item-link-wrapper"):
                name = entry["data-item-name"]
                image = entry.select_one("img")
                record = {"name": name, "id": slug(name), "category": category,
                          "tier": tier, "mode": mode,
                          "cost": int(cost_label) if cost_label.isdigit() else None,
                          "wiki_url": image.parent["href"]}
                items.append(record)
                files[("items", slug(name))] = file_name(image)

    if len(heroes) < 30 or len(items) < 100 or len(files) != len(heroes) + len(items):
        raise ValueError("Unexpected wiki structure or duplicate IDs; review before importing.")
    urls = image_urls(list(dict.fromkeys(files.values())))
    def download(entry):
        (kind, identifier), filename = entry
        filename_on_disk = (
            HERO_ICON_OVERRIDES.get(identifier, identifier + ".png")
            if kind == "heroes" else identifier + ".png"
        )
        relative = f"{kind}/{filename_on_disk}"
        target = ASSETS / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        if kind == "heroes" and identifier in HERO_ICON_OVERRIDES:
            if not target.is_file():
                raise FileNotFoundError(f"Missing supplied portrait: {target}")
            return (kind, identifier), {
                "icon": "recommender/wiki/" + relative,
                "icon_source": "",
                "icon_credit": "User-provided portrait",
            }
        content = fetch(urls[filename])
        if not content.startswith(b"\x89PNG\r\n\x1a\n"):
            raise ValueError("Expected PNG: " + filename)
        target.write_bytes(content)
        return (kind, identifier), {
            "icon": "recommender/wiki/" + relative,
            "icon_source": "https://deadlock.wiki/File:" + filename.replace(" ", "_"),
        }
    with ThreadPoolExecutor(max_workers=5) as pool:
        images = dict(pool.map(download, files.items()))
    for kind, records in (("heroes", heroes), ("items", items)):
        for record in records:
            record.update(images[(kind, record["id"])])
    catalog = {"source": "https://deadlock.wiki/", "retrieved_utc": datetime.now(timezone.utc).date().isoformat(),
               "heroes": heroes, "items": items}
    CATALOG.write_text(json.dumps(catalog, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Imported {len(heroes)} heroes and {len(items)} items.")


if __name__ == "__main__":
    main()
