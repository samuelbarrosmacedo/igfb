import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1990 import ARCHIVE, ROOT, _archive_lines, build_review, review_lines


class Participation1990Test(unittest.TestCase):
    def test_roster_fixtures_and_tables(self):
        report = build_review()
        self.assertEqual(report["archived_sha256"],
                         "796407bd3df7efed70d5d14b78d8e33584cb39d7bcb7717248c3b3775436400a")
        self.assertEqual((report["candidate_count"], report["mapped_count"], report["numeric_fixtures"]),
                         (20, 16, 190))
        groups = report["phase_evidence"]
        self.assertEqual([g["numeric_fixtures"] for g in groups.values()], [100, 45, 45])
        self.assertIsNone(groups["second_group_b"]["numbered_rounds"])
        self.assertEqual(groups["second_group_b"]["source_repeated_group_blocks"], 9)
        rows = {r["match_name"]: r for r in report["participants"]}
        self.assertEqual(rows["Internacional-RS"]["club_id"], "internacional")
        self.assertEqual(rows["Internacional-SP"]["source_city"], "Limeira")
        self.assertEqual(rows["Bragantino"]["club_id"], "bragantino")
        self.assertEqual({name for name, r in rows.items() if r["club_id"] is None},
                         {"Internacional-SP", "São José", "Goiás", "Náutico"})
        self.assertTrue(all(r["played_games"] == r["source_table_games"] == 19 and not r["approved"]
                            for r in rows.values()))

    def test_repeated_group_label_is_not_a_round_or_new_group(self):
        with ZipFile(ROOT / ARCHIVE) as bundle:
            lines = _archive_lines(bundle.read("br1990.bin"))
        catalog = {r["id"] for r in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        stage = lines.index("Second Stage")
        first_b = lines.index("Group B", stage)
        next_b = lines.index("Group B", first_b + 1)
        with self.assertRaisesRegex(ValueError, "Marcador de bloco"):
            review_lines(lines[:next_b] + ["Round 2"] + lines[next_b + 1:], catalog)
        with self.assertRaisesRegex(ValueError, "cobertura por bloco"):
            review_lines(lines[:next_b] + lines[next_b + 1:], catalog)

    def test_public_export_invariance(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertFalse(before["ranking.json"]["publication_authorized"])
