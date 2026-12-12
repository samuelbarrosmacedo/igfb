import json
import re
import unittest

from igfb_agent.serie_a_identity_review import build_identity_review
from igfb_agent.serie_a_standings_review import ROOT


class DocumentaryPresenceCoverageTest(unittest.TestCase):
    def test_470_unique_presence_records_without_scoring(self):
        folder = ROOT / "docs/evidence"
        documentary = {}
        historical_sources = list(folder.glob("serie-a-*-presencas-e-transic*.json"))
        modern_sources = list(folder.glob("presencas-documentais-serie-a-*.json"))
        for source in historical_sources + modern_sources:
            record = json.loads(source.read_text())
            self.assertEqual(record["approved_results"],0,source.name)
            self.assertIs(record["ranking_authorized"],False,source.name)
            key = "index_eligibility_decided" if "index_eligibility_decided" in record else "eligibility_decided"
            self.assertIs(record[key],False,source.name)
            for key,edition in record.items():
                if not re.fullmatch(r"\d{4}_serie_a_presence",key):
                    continue
                y = int(key[:4])
                self.assertNotIn(y,documentary)
                self.assertEqual(edition["edition_id"],f"brasileirao:{y}")
                documentary[y] = [c["club_id"] for c in edition["club_editions"]]
            for edition in record.get("editions",[]):
                y = edition["year"]
                self.assertNotIn(y,documentary)
                self.assertEqual(edition["edition_id"],f"brasileirao:{y}")
                documentary[y] = edition["club_ids"]

        self.assertEqual(set(documentary), set(range(2003,2026)))
        archived = build_identity_review()["rows"]
        for year,clubs in documentary.items():
            with self.subTest(year=year):
                expected_count = 24 if year in (2003,2004) else 22 if year == 2005 else 20
                self.assertEqual(len(clubs),expected_count)
                self.assertEqual(len(clubs),len(set(clubs)))
                self.assertEqual(set(clubs),{r["club_id_candidate"] for r in archived if r["year"]==year})
        self.assertEqual(sum(map(len,documentary.values())),470)
