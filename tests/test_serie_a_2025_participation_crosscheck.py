"""Keep documentary participation separate from eligibility and score."""
import json
import unittest

from igfb_agent.serie_a_documentary_crosscheck import summarize_crosschecked_participations
from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import ROOT, CBF_FINAL_URL, build_review


class SerieACrosscheckTest(unittest.TestCase):
    def test_official_final_table_matches_rsssf_and_catalog(self):
        cases = {2020: ("2020", {"atletico_go", "goias"}),
                 2021: ("2021", {"america_mg", "atletico_go", "cuiaba", "chapecoense"}),
                 2022: ("2022", {"america_mg", "goias", "cuiaba", "atletico_go", "avai"}),
                 2023: ("2023", {"cuiaba", "goias", "america_mg"}),
                 2024: ("2024", {"criciuma", "atletico_go", "cuiaba"}),
                 2025: ("2025/1779", set())}
        for year, (path, proposed) in cases.items():
            with self.subTest(year=year):
                self.check_edition(year, path, proposed)

    def test_documentary_queue_separates_catalog_from_proposal(self):
        summary = summarize_crosschecked_participations()
        self.assertEqual((summary["occurrences"], summary["catalog_links"], summary["identity_proposals"]),
                         (120, 103, 17))
        self.assertEqual(len(summary["proposed_club_ids"]), 7)
        self.assertIs(summary["ranking_authorized"], False)

    def check_edition(self, year, path, proposed):
        suffix = "rsssf-org" if year == 2021 else "cbf"
        evidence = json.loads((ROOT / f"docs/evidence/serie-a-{year}-{suffix}-final.json").read_text(encoding="utf-8"))
        self.assertEqual(evidence["edition_id"], f"brasileirao:{year}")
        table = next(t for t in build_review()["tables"] if t["year"] == year)
        if year == 2021:
            self.assertEqual(evidence["source_kind"], "normalized_transcription_of_rsssf_org_final_table")
            self.assertEqual(evidence["source_url"], "https://www.rsssf.org/tablesb/braz2021.html")
            self.assertEqual(table["source_kind"], "cbf_normalized_final_table")
            self.assertEqual(table["evidence_id"], "cbf-a-final-2021")
            self.assertEqual(table["source_url"], CBF_FINAL_URL.format(year))
        else:
            self.assertEqual(evidence["source_kind"], "manual_transcription_of_cbf_final_table")
            self.assertEqual(evidence["source_url"], f"https://www.cbf.com.br/futebol-brasileiro/tabelas/campeonato-brasileiro/serie-a/{path}")
            self.assertEqual(table["source_kind"], "archived_rsssf")
            self.assertEqual(table["evidence_id"], f"rsssf-a-{year}")
        candidates = [r for r in build_identity_review()["rows"] if r["year"] == year]
        self.assertEqual({r["club_id_candidate"] for r in candidates
                          if r["status"] == "proposed_identity_candidate"}, proposed)
        self.assertEqual(sum(r["status"] == "catalog_candidate" for r in candidates), 20 - len(proposed))
        ids = {row["position"]: row["club_id_candidate"] for row in candidates
               if row["status"] in {"catalog_candidate", "proposed_identity_candidate"} and row["approved"] is False}
        transcribed = [dict(zip(evidence["columns"], row, strict=True)) for row in evidence["rows"]]
        self.assertEqual([row["position"] for row in transcribed], list(range(1, 21)))
        self.assertTrue(all(row["source_club"] for row in transcribed))
        if year == 2020:
            self.assertEqual([(r["position"], r["club_id"]) for r in transcribed if r["source_club"] == "Atlético"],
                             [(3, "atletico_mg"), (13, "atletico_go")])
        self.assertEqual(len({row["club_id"] for row in transcribed}), 20)
        self.assertEqual(len(set(ids.values())), 20)
        keys = ("position", "points", "played", "wins", "draws", "losses", "goals_for", "goals_against")
        self.assertEqual([(tuple(r[k] for k in keys), r["club_id"]) for r in transcribed],
                         [(tuple(r[k] for k in keys), ids[r["position"]]) for r in table["rows"]])
        self.assertTrue(all(row["played"] == 38 for row in transcribed))
        self.assertIs(table["approved"], False)
