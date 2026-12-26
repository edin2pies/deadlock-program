from pathlib import Path
from html import escape
from django.conf import settings
from django.test import TestCase
from django.urls import reverse
from . import catalog, counters


class WorkspaceTests(TestCase):
    def test_counter_sheet_matches_wiki_roster_and_standard_items(self):
        self.assertEqual(set(counters.COUNTERS), {h["name"] for h in catalog.heroes()})
        standard = {i["name"] for i in catalog.items() if i["mode"] == "Standard"}
        for hero, items in counters.COUNTERS.items():
            self.assertEqual(len(items), 5, hero)
            self.assertEqual(len(set(items)), 5, hero)
            self.assertTrue(set(items) <= standard, hero)

    def test_counter_results_rank_shared_items_and_deduplicate_heroes(self):
        results = counters.recommendations(["Apollo", "Calico", "Apollo"])
        self.assertEqual(results[0][1]["count"], 2)
        self.assertEqual(results[0][1]["heroes"], ["Apollo", "Calico"])
        response = self.client.post(reverse("item_recommender"), {
            "player_hero": "Abrams", "enemy_heroes": ["Apollo", "Calico"],
        })
        self.assertContains(response, "Shared counters")
        self.assertContains(response, "Slowing Hex")
        self.assertContains(response, "2 matches")
        self.assertTemplateUsed(response, "recommender/item_recommender.html")
        self.assertTemplateNotUsed(response, "recommender/results.html")

    def test_every_hero_can_submit_the_planner(self):
        for hero in catalog.heroes():
            with self.subTest(hero=hero["name"]):
                response = self.client.post(reverse("item_recommender"), {
                    "player_hero": "Abrams", "enemy_heroes": [hero["name"]],
                })
                self.assertContains(response, "Counter items")
                self.assertEqual(len(response.context["preferred_sorted"]), 5)

    def test_overview_and_tools_render(self):
        for route in ('home', 'item_recommender', 'hero_stats'):
            with self.subTest(route=route):
                self.assertEqual(self.client.get(reverse(route)).status_code, 200)

    def test_planner_validates_and_displays_results(self):
        url = reverse('item_recommender')
        invalid = self.client.post(url, {'player_hero': 'Unknown', 'enemy_heroes': ['Abrams']})
        self.assertContains(invalid, 'Please choose a valid hero')
        result = self.client.post(url, {'player_hero': 'Abrams', 'enemy_heroes': ['Bebop']})
        self.assertContains(result, 'Recommendations')
        self.assertContains(result, 'Bebop')

    def test_stats_handles_invalid_input(self):
        response = self.client.get(reverse('hero_stats'), {'hero': 'abrams', 'level': 'invalid'})
        self.assertContains(response, 'Choose a valid hero and level.')
        valid = self.client.get(reverse('hero_stats'), {'hero': 'abrams', 'level': '5'})
        self.assertContains(valid, 'Level 5')

    def test_wiki_catalog_assets_and_routes(self):
        static_root = Path(settings.BASE_DIR) / "static"
        for record in catalog.heroes() + catalog.items():
            self.assertTrue((static_root / record["icon"]).is_file(), record["name"])
            self.assertTrue(record["wiki_url"].startswith("https://deadlock.wiki/"))
        self.assertGreater(len(catalog.heroes()), 30)
        self.assertGreater(len(catalog.items()), 100)
        for route in ("hero_library", "item_library"):
            self.assertEqual(self.client.get(reverse(route)).status_code, 200)

    def test_all_hero_stats_and_item_filters(self):
        for hero in catalog.heroes():
            self.assertTrue({"health", "health_regen", "move_speed", "stamina"} <= hero["stats"].keys())
            response = self.client.get(reverse("hero_stats"), {"hero": hero["id"], "level": 5})
            self.assertContains(response, escape(hero["name"]))
        response = self.client.get(reverse("item_library"), {"category": "Vitality", "mode": "Standard"})
        self.assertTrue(all(i["category"] == "Vitality" and i["mode"] == "Standard"
                            for i in response.context["page"]))
