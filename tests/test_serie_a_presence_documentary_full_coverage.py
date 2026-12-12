import json
from pathlib import Path
import unittest
from unittest.mock import patch

from igfb_agent.serie_a_documentary_presence_coverage import (
    SOURCES, summarize_documentary_presence_coverage,
)
from igfb_agent.serie_a_standings_review import ROOT


class DocumentaryPresenceCoverageTest(unittest.TestCase):
    def test_470_unique_presence_records_without_scoring(self):
        result = summarize_documentary_presence_coverage()
        self.assertEqual((result["editions"],result["occurrences"]),(23,470))
        self.assertEqual({year:result["by_year"][year] for year in (2003,2004,2005)},
                         {2003:24,2004:24,2005:22})
        self.assertEqual(set(result["by_year"]),set(range(2003,2026)))
        self.assertEqual(result["approved_results"],0)
        self.assertIs(result["eligibility_decided"],False)
        self.assertIs(result["ranking_authorized"],False)

    def test_declines_duplicates_and_false_eligibility(self):
        target = ROOT / "docs/evidence" / SOURCES[0]
        data = json.loads(target.read_bytes())
        original = Path.read_bytes

        def read_with_edit(path):
            return json.dumps(data).encode() if path == target else original(path)

        with patch.object(Path,"read_bytes",read_with_edit):
            # A presence-only ledger cannot claim eligibility.
            data["index_eligibility_decided"] = True
            with self.assertRaisesRegex(ValueError,"extrapola presença factual"):
                summarize_documentary_presence_coverage()
            data["index_eligibility_decided"] = False
            clubs = data["2003_serie_a_presence"]["club_editions"]
            clubs[1]["club_id"] = clubs[0]["club_id"]
            with self.assertRaisesRegex(ValueError,"inválida ou repetida"):
                summarize_documentary_presence_coverage()
