import unittest

from igfb_agent.editorial_standings import build_standings
from igfb_agent.public_export import build_public_data
from igfb_agent.serie_a_identity_review import build_identity_review


class SerieAEditorialCatalogueAdditionsTest(unittest.TestCase):
    def test_cards_open_without_review_or_scoring_changes(self):
        ids = {
            "america_rn": ("RN", "Natal", {2007}),
            "gremio_barueri": ("SP", "Barueri", {2009, 2010}),
            "ipatinga": ("MG", "Ipatinga", {2008}),
            "joinville": ("SC", "Joinville", {2015}),
            "nautico": ("PE", "Recife", {2007, 2008, 2009, 2012, 2013}),
            "paysandu": ("PA", "Belém", {2003, 2004, 2005}),
            "santa_cruz": ("PE", "Recife", {2006, 2016}),
        }
        output = build_public_data(current_year=2026)
        public = {c["id"]: c for c in output["clubs.json"]["clubs"]}
        identity = build_identity_review()
        standings = build_standings()
        self.assertEqual(len(public), 111)
        self.assertEqual(len({r["club_id_candidate"] for r in identity["rows"]} & public.keys()), 45)
        for cid, (state, city, seasons) in ids.items():
            with self.subTest(club=cid):
                card = public[cid]
                self.assertEqual((card["state"], card["city"]), (state, city))
                self.assertTrue(all(card[k] is None for k in
                                    ("crest", "titles", "participations", "relegations", "score")))
                linked = {table["year"] for table in standings if any(r[2] == cid for r in table["rows"])}
                self.assertEqual(linked, seasons)
                reviewed = [r for r in identity["rows"] if r["club_id_candidate"] == cid]
                self.assertEqual({r["year"] for r in reviewed}, seasons)
                self.assertTrue(all(r["approved"] is False and r["status"] == "proposed_identity_candidate"
                                    for r in reviewed))
        self.assertEqual({t["year"]: r[1] for t in standings for r in t["rows"]
                          if r[2] == "gremio_barueri"}, {2009: "Barueri", 2010: "Grêmio Prudente"})
        self.assertEqual(output["manifest.json"]["approved_results"], 54)
        self.assertIs(output["ranking.json"]["publication_authorized"], False)
        self.assertEqual(output["ranking.json"]["ranking"], [])
