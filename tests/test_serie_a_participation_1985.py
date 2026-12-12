import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1985 import ARCHIVE, ROOT, _archive_lines, build_review, review_lines


class Participation1985Test(unittest.TestCase):
    def test_roster_routes_stage_coverage_and_literal_group(self):
        report = build_review()
        rows = {r["match_name"]: r for r in report["participants"]}
        self.assertEqual(len(rows), 44)
        self.assertEqual(report["mapped_count"], 19)
        self.assertEqual(report["entry_route_counts"],
                         {"source_historical_ranking": 20, "prior_taca_cbf": 2, "state_roster": 22})
        self.assertEqual({name: r["source_group"] for name, r in rows.items()
                          if r["entry_route"] == "prior_taca_cbf"}, {"Remo": "C", "Uberlândia": "D"})
        self.assertEqual(report["first_phase_fixture_counts"], {"AB": [100, 100], "C": [66, 66], "D": [66, 66]})
        groups = report["second_phase_groups"]
        self.assertEqual(sum(row["fixtures"] for row in groups.values()), 48)
        self.assertEqual(groups["G"]["source_group"], "F")
        self.assertEqual(groups["G"]["participants"], ["Corinthians", "Coritiba", "Joinville", "Sport"])
        self.assertTrue(groups["G"]["derived_group_source_url"].startswith("https://hemeroteca-pdf.bn.gov.br/"))
        self.assertEqual(rows["Flamengo-RJ"]["club_id"], "flamengo")
        self.assertIsNone(rows["Flamengo-PI"]["club_id"])
        self.assertEqual(rows["Botafogo-RJ"]["club_id"], "botafogo")
        self.assertIsNone(rows["Botafogo-PB"]["club_id"])
        self.assertEqual((rows["Bangu"]["club_id"], rows["Bangu"]["source_group"],
                          rows["Bangu"]["entry_route"]), ("bangu", "D", "state_roster"))
        self.assertIs(rows["Bangu"]["approved"], False)
        self.assertNotEqual(rows["Vila Nova-GO"]["source_uf"], rows["Villa Nova-MG"]["source_uf"])
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)
        self.assertTrue(all(r["approved"] is False for r in rows.values()))

    def test_rejects_roster_stage_and_late_heading_drift(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            lines = _archive_lines(bundle.read("br1985.bin"))
        clubs = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        second = lines.index("Second Phase")
        repeated = [i for i in range(second, len(lines)) if lines[i] == "Group F"][1]
        with self.assertRaisesRegex(ValueError, "Cabeçalhos literais"):
            review_lines(lines[:repeated] + ["Group G"] + lines[repeated + 1:], clubs)
        for original, changed in (("Flamengo FC (Teresina-PI)", "Flamengo FC (Rio de Janeiro-RJ)"),
                                  ("[Leomir, Roberto Bertuço, Romerito; Roberto Dinamite (3), Rômulo, Cláudio",
                                   "[Leomir, Roberto Bertuço, Romerito; Dinamite (3), Rômulo, Cláudio"),
                                  ("Since Sport had already won the first stage", "Since Ceará had already won the first stage")):
            altered = [line.replace(original, changed) for line in lines]
            self.assertNotEqual(lines, altered)
            with self.assertRaises(ValueError):
                review_lines(altered, clubs)

    def test_public_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
