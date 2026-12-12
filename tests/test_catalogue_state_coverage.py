import json
import unittest
from pathlib import Path

from igfb_agent.public_export import build_public_data


class CatalogueStateCoverageTest(unittest.TestCase):
    def test_added_states_have_club_level_provenance(self):
        root = Path(__file__).resolve().parents[1]
        cfg = json.loads((root / "config/observatory.json").read_text())
        docs = root / "docs/evidence/elencos-regulamentares-serie-a-2018-2025.json"
        first = {}
        for edition in json.loads(docs.read_text())["editions"]:
            for row in edition["clubs"]:
                first.setdefault(row["club_id"], (row["uf"], edition["year"]))
        clubs = {x["id"]: x for x in cfg["clubs"]}
        sources = {x["id"]: x for x in cfg["sources"]}
        selected = {k: c for k,c in clubs.items() if any(
            sid.startswith("cbf-rec-serie-a-") and sid.endswith("-uf") for sid in c["identity_source_ids"])}
        self.assertEqual(set(selected), {"athletico_pr", "atletico_mg", "bahia", "botafogo",
            "corinthians", "coritiba", "cruzeiro", "flamengo", "fluminense", "gremio",
            "internacional", "palmeiras", "santos", "sao_paulo", "vasco"})
        for cid,c in selected.items():
            uf,year = first[cid]
            sid = f"cbf-rec-serie-a-{year}-uf"
            self.assertEqual(c["state"], uf)
            self.assertIn(sid, c["identity_source_ids"])
            self.assertEqual(sources[sid]["publisher"], "CBF")
        for cid,uf in (("guarani","SP"), ("madureira","RJ")):
            self.assertEqual(clubs[cid]["state"], uf)
            self.assertIn(f"cbf-{cid}-uf-ficha", clubs[cid]["identity_source_ids"])
        self.assertGreaterEqual(len(clubs), 48)
        self.assertTrue(all(c["state"] for c in clubs.values()))
        public = build_public_data(current_year=2026)
        self.assertEqual(public["manifest.json"]["approved_results"], 54)
        self.assertEqual(public["ranking.json"]["ranking"], [])
        self.assertIs(public["ranking.json"]["publication_authorized"], False)
