from django.core.paginator import Paginator
from django.shortcuts import render

from . import catalog, counters
from .forms import HeroForm, HeroStatsForm


def home(request):
    return render(request, "recommender/home.html", {
        "hero_count": len(catalog.heroes()), "item_count": len(catalog.items()),
    })


def item_recommender(request):
    form = HeroForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        player = form.cleaned_data["player_hero"]
        opponents = list(dict.fromkeys(form.cleaned_data["enemy_heroes"]))
        items = {item["name"]: item for item in catalog.items() if item["mode"] == "Standard"}
        priority, other = [], []
        for name, details in counters.recommendations(opponents):
            if name not in items:
                continue
            details["icon"] = items[name]["icon"]
            target = priority if len(opponents) == 1 or details["count"] > 1 else other
            target.append((name, details))
        return render(request, "recommender/item_recommender.html", {
            "show_results": True,
            "player_hero": player, "opponents": opponents,
            "preferred_sorted": priority, "remaining_sorted": other,
            "counter_source": counters.SOURCE_URL,
        })
    return render(request, "recommender/item_recommender.html", {
        "form": form, "heroes": catalog.heroes(),
        "selected_heroes": form["enemy_heroes"].value() or [],
        "selected_player": form["player_hero"].value() or "",
    })


def hero_stats(request):
    data = request.GET if request.GET else {"hero": "abrams", "level": 1}
    form = HeroStatsForm(data)
    stats = None
    if form.is_valid():
        hero = next(h for h in catalog.heroes() if h["id"] == form.cleaned_data["hero"])
        level = form.cleaned_data["level"]
        base = hero["stats"]
        health = base["health"] + base.get("health_growth", 0) * (level - 1)
        stats = {"name": hero["name"], "level": level, "icon": hero["icon"], "metrics": [
            {"label": "Health", "current": health, "base": base["health"]},
            {"label": "Health regen", "current": base["health_regen"], "base": base["health_regen"]},
            {"label": "Move speed", "current": base["move_speed"], "base": base["move_speed"]},
            {"label": "Stamina", "current": base["stamina"], "base": base["stamina"]},
        ]}
    return render(request, "recommender/hero_stats.html", {"form": form, "stats": stats})


def hero_library(request):
    query = request.GET.get("q", "").strip()[:100]
    heroes = [h for h in catalog.heroes() if query.casefold() in
              " ".join([h["name"], *h["tags"]]).casefold()]
    return render(request, "recommender/hero_library.html", {
        "heroes": heroes, "query": query, "total": len(catalog.heroes()),
    })


def item_library(request):
    query = request.GET.get("q", "").strip()[:100]
    category = request.GET.get("category", "")
    mode = request.GET.get("mode", "")
    categories = ("Weapon", "Spirit", "Vitality")
    modes = ("Standard", "Street Brawl", "Festive")
    items = [i for i in catalog.items()
             if query.casefold() in i["name"].casefold()
             and (category not in categories or i["category"] == category)
             and (mode not in modes or i["mode"] == mode)]
    page = Paginator(items, 24).get_page(request.GET.get("page"))
    return render(request, "recommender/item_library.html", {
        "page": page, "query": query, "category": category, "mode": mode,
        "categories": categories, "modes": modes, "total": len(catalog.items()),
    })
