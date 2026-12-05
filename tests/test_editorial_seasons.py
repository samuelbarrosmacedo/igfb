import hashlib
import json
from unittest import TestCase
from urllib.parse import urlparse

from igfb_agent.editorial_cups import build_editorial_cups, render
from igfb_agent.editorial_standings import ROOT, build_standings
from igfb_agent.public_export import build_public_data


class EditorialSeasonsTests(TestCase):
    base = ROOT / "web/src/data"

    def test_full_modern_tables_are_reproducible(self):
        data = build_standings()
        self.assertEqual(data, json.loads((self.base / "editorial-standings.json").read_text()))
        self.assertEqual([d["year"] for d in data], list(range(2003, 2027)))
        self.assertEqual(sum(len(d["rows"]) for d in data), 490)
        current = data[-1]["rows"]
        self.assertEqual([x[3] for x in current], [82,75,72,63,60,58,56,53,53,52,49,47,47,44,44,44,43,41,32,25])
        self.assertEqual(current[-2:], [[19,"Remo",None,32,38,-25],[20,"Chapecoense",None,25,38,-37]])

    def test_other_competitions_and_scheduled_not_a_result(self):
        data = build_editorial_cups()
        self.assertEqual((self.base / "editorial-cups.json").read_text(), render(data))
        index = {(t["competition"], t["year"]): t for t in data}
        self.assertEqual(len(index), 94)
        self.assertEqual(len([t for t in data if t["competition"] == "libertadores"]), 56)
        self.assertEqual(len([t for t in data if t["competition"] == "copa_do_brasil"]), 38)
        current = index["copa_do_brasil",2026]
        self.assertTrue(current["scheduled"])
        self.assertEqual([(r["name"],r["role"]) for r in current["rows"]], [("Grêmio","Finalista"),("Palmeiras","Finalista")])

    def test_editorial_assets_link_to_reviewed_bytes(self):
        assets = json.loads((self.base / "editorial-crests.json").read_text())
        self.assertTrue({"Remo", "Chapecoense"} <= assets.keys())
        for asset in assets.values():
            self.assertEqual(urlparse(asset["source_url"]).hostname,"commons.wikimedia.org")
            self.assertTrue(asset["path"].startswith("assets/identities/editorial-"))
            self.assertEqual(hashlib.sha256((ROOT/"web/public"/asset["path"]).read_bytes()).hexdigest(), asset["sha256"])

    def test_editorial_views_do_not_leak_to_ranking(self):
        data = build_public_data(current_year=2026)
        self.assertEqual(data["manifest.json"]["approved_results"],54)
        self.assertEqual(data["manifest.json"]["scope"]["last_year"],2025)
        self.assertFalse(data["ranking.json"]["publication_authorized"])
        self.assertEqual(data["ranking.json"]["ranking"],[])
