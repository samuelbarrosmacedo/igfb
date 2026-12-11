import json
import unittest

from igfb_agent.copa_do_brasil_catalog_crosswalk import (
    NEW, ROOT, build_crosswalk, build_overlay, load_overlay, reconcile_catalog,
)
from igfb_agent.public_export import build_public_data


class CatalogCrosswalkTest(unittest.TestCase):
    def test_six_ids_with_correct_final_and_role(self):
        self.assertEqual(
            [(r["edition_id"], r["outcome"], r["club_id"]) for r in build_crosswalk()],
            [
                ("copa_do_brasil:1990", "runner_up", "goias"),
                ("copa_do_brasil:1991", "champion", "criciuma"),
                ("copa_do_brasil:2002", "runner_up", "brasiliense"),
                ("copa_do_brasil:2004", "champion", "santo_andre"),
                ("copa_do_brasil:2005", "champion", "paulista_jundiai"),
                ("copa_do_brasil:2007", "runner_up", "figueirense"),
            ],
        )
        public = build_public_data(current_year=2026)
        new = [c for c in public["clubs.json"]["clubs"] if c["id"] in NEW]
        self.assertEqual(len(new), 4)
        self.assertTrue(all(c["crest"] is None for c in new))
        self.assertEqual(public["manifest.json"]["approved_results"], 54)
        self.assertEqual(public["ranking.json"]["ranking"], [])
        self.assertFalse(public["ranking.json"]["publication_authorized"])

    def test_rejects_homonym_and_duplicate(self):
        catalog = json.loads((ROOT / "config/observatory.json").read_text())
        ids = build_overlay()["resolved_identities"]
        finals = load_overlay()
        with self.assertRaises(ValueError):
            reconcile_catalog(ids + ids[:1], finals, catalog)
        next(c for c in catalog["clubs"] if c["id"] == "paulista_jundiai")["city"] = "São Paulo"
        with self.assertRaisesRegex(ValueError, "localidade"):
            reconcile_catalog(ids, finals, catalog)
