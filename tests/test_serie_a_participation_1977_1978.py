import json
import unittest
from zipfile import ZipFile

from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_participation_1977_1978 import ARCHIVE, ROOT, _archive_lines, build_review, review_edition


class Participation1977And1978Test(unittest.TestCase):
    def test_sources_and_edited_roster_exceptions(self):
        report = build_review()
        a, b = report["editions"]
        self.assertEqual((a["participant_count"], b["participant_count"]), (62, 74))
        self.assertEqual((a["mapped_count"], b["mapped_count"]), (22, 21))
        self.assertEqual([sum(v["games"] for v in e["first_phase_groups"].values()) for e in (a, b)], [290, 420])
        self.assertEqual([a["roster_listed_count"], b["roster_listed_count"]], [62, 72])
        self.assertEqual({p["match_name"] for p in b["ignored_roster_duplicates"]},
                         {"Botafogo-PB", "Villa Nova-MG"})
        self.assertEqual({p["match_name"] for p in b["participants"] if not p["roster_listed"]},
                         {"Santa Cruz", "Sport"})
        for row in b["participants"]:
            if not row["roster_listed"]:
                self.assertEqual(row["source_group"], "B")
                self.assertTrue(all(row[k] is None for k in ("source_name", "source_location", "source_uf", "club_id")))
        names = {p["match_name"]: p for p in b["participants"]}
        self.assertEqual(names["Flamengo-RJ"]["club_id"], "flamengo")
        self.assertIsNone(names["Flamengo-PI"]["club_id"])
        self.assertIsNone(names["Nacional"]["club_id"])
        self.assertIsNone(names["Fast"]["club_id"])
        self.assertEqual(names["Comercial-MT"]["source_location"], "Campo Grande-MT")
        self.assertEqual(names["Comercial-SP"]["source_location"], "Ribeirão Preto-SP")
        self.assertEqual(names["Operário/CG-MT"]["source_uf"], "MT")
        self.assertEqual(report["participation_candidates"], 136)
        self.assertEqual(report["approved_results"], 0)
        self.assertIs(report["ranking_authorized"], False)

    def test_throws_if_roster_duplicate_or_fixture_changes(self):
        with ZipFile(ROOT / ARCHIVE) as archive:
            lines = _archive_lines(archive.read("br1978.bin"))
        clubs = {c["id"] for c in json.loads((ROOT / "config/observatory.json").read_text())["clubs"]}
        bad = [line.replace("Chapecoenses", "Chapecoens") for line in lines]
        with self.assertRaisesRegex(ValueError, "Cobertura"):
            review_edition(bad, 1978, clubs)
        idx = next(i for i, line in enumerate(lines) if line.startswith("Botafogo FC (João Pessoa-PB)")
                   and "Villa Nova AC" in line)
        bad = list(lines)
        bad[idx] = bad[idx].replace("João Pessoa-PB", "Outra Cidade-PB")
        with self.assertRaisesRegex(ValueError, "Duplicado"):
            review_edition(bad, 1978, clubs)

    def test_public_export_invariant(self):
        options = {"generated_at": "2026-12-05T00:00:00Z"}
        before = build_public_data(**options)
        build_review()
        self.assertEqual(build_public_data(**options), before)
        self.assertEqual(before["manifest.json"]["approved_results"], 54)
        self.assertEqual(before["ranking.json"]["ranking"], [])
        self.assertIs(before["ranking.json"]["publication_authorized"], False)
