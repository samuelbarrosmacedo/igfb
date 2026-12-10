"""Keep documentary participation separate from eligibility and score."""
import json
import unittest

from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import ROOT, build_review


class SerieA2025CrosscheckTest(unittest.TestCase):
    def test_official_final_table_matches_rsssf_and_catalog(self):
        evidence = json.loads((ROOT / "docs/evidence/serie-a-2025-cbf-final.json").read_text(encoding="utf-8"))
        self.assertEqual(evidence["edition_id"], "brasileirao:2025")
        self.assertEqual(evidence["source_kind"], "manual_transcription_of_cbf_final_table")
        self.assertEqual(evidence["source_url"], "https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/2025/1779")
        table = next(t for t in build_review()["tables"] if t["year"] == 2025)
        self.assertEqual(table["source_kind"], "archived_rsssf")
        self.assertEqual(table["evidence_id"], "rsssf-a-2025")
        candidates = [r for r in build_identity_review()["rows"] if r["year"] == 2025]
        ids = {row["position"]: row["club_id_candidate"] for row in candidates
               if row["status"] == "catalog_candidate" and row["approved"] is False}
        official = [dict(zip(evidence["columns"], row, strict=True)) for row in evidence["rows"]]
        self.assertEqual([row["position"] for row in official], list(range(1, 21)))
        self.assertEqual(len({row["source_club"] for row in official}), 20)
        self.assertEqual(len(set(ids.values())), 20)
        keys = ("position", "points", "played", "wins", "draws", "losses", "goals_for", "goals_against")
        self.assertEqual([(tuple(r[k] for k in keys), r["club_id"]) for r in official],
                         [(tuple(r[k] for k in keys), ids[r["position"]]) for r in table["rows"]])
        self.assertTrue(all(row["played"] == 38 for row in official))
        self.assertIs(table["approved"], False)
