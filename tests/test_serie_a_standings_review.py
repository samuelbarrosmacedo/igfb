import unittest

from igfb_agent.serie_a_standings_review import (
    CBF_FINAL_ROWS, _institutional_rows, _reconciled_row, build_review, parse_table,
)


def fixture(*, year=2025, matches=38, duplicate=False, changed=False):
    rows = []
    for rank in range(1, 21):
        tail = " Relegated" if rank > 16 else ""
        rows.append(f"{rank}.Clube {rank} {matches} 10 8 20 35- 50 38{tail}")
    text = "\n".join(rows)
    if duplicate:
        text += "\n\nTable:\n" + (text.replace("Clube 1 ", "Outro ") if changed else text)
    return ("<pre>" + text + "</pre>").encode()


class SerieAStandingsReviewTests(unittest.TestCase):
    def test_complete_table_and_explicit_relegation(self):
        rows = parse_table(fixture(), 2025)
        self.assertEqual(len(rows), 20)
        self.assertEqual(sum(r.relegation_label for r in rows), 4)
        self.assertEqual(rows[0].source_club, "Clube 1")

    def test_duplicate_identical_is_accepted(self):
        self.assertEqual(len(parse_table(fixture(duplicate=True), 2025)), 20)

    def test_conflicting_tables_are_rejected(self):
        with self.assertRaises(ValueError):
            parse_table(fixture(duplicate=True, changed=True), 2025)

    def test_partial_season_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_table(fixture(matches=37), 2025)

    def test_pre_2003_is_rejected(self):
        with self.assertRaises(ValueError):
            parse_table(fixture(), 2002)

    def test_structured_table_2018(self):
        header = ["Pos", "Team", "PTS", "M", "W", "D", "L", "GF", "GA"]
        def tr(cells):
            return "<tr>" + "".join(f"<td>{x}</td>" for x in cells) + "</tr>"
        html = "<table>" + tr(header) + "".join(
            tr([n, f"Clube {n}", 38, 38, 10, 8, 20, 35, 50])
            for n in range(1, 21)) + "</table>"
        rows = parse_table(html.encode(), 2018)
        self.assertEqual(len(rows), 20)
        self.assertFalse(any(r.relegation_label for r in rows))

    def test_structured_implicit_tags_and_separators(self):
        header = ["Pos", "Team", "PTS", "M", "W", "D", "L", "GF", "GA"]
        def tr(cells):
            return "<tr>" + "".join(f"<td>{x}" for x in cells)
        html = "<table>" + tr(header)
        for n in range(1, 21):
            html += tr([n, f"Clube {n}", 38, 38, 10, 8, 20, 35, 50])
            if n == 1:
                html += '<tr><td colspan="23">\n'
        self.assertEqual(len(parse_table((html + "</table>").encode(), 2018)), 20)

    def test_cbf_rejects_partial_or_duplicate_names(self):
        rows = CBF_FINAL_ROWS[2019]
        with self.assertRaises(ValueError):
            _institutional_rows(2019, rows[:-1])
        duplicate = (2, rows[0][1], *rows[1][2:])
        with self.assertRaises(ValueError):
            _institutional_rows(2019, (rows[0], duplicate, *rows[2:]))

    def test_repair_does_not_use_partial_fixture(self):
        suspicious = (45, 17, 12, 17, 57, 59, 63)
        self.assertEqual(_reconciled_row(2004, "Figueirense", suspicious,
                                         ["Figueirense   1-0  Internacional"], 24),
                         suspicious)

    def test_archive_real_tables(self):
        report = build_review()
        tables = {t["year"]: t for t in report["tables"]}
        self.assertEqual(set(tables) | {g["year"] for g in report["gaps"]},
                         set(range(2003, 2026)))
        print("SERIE_A_REVIEW", {k: v for k, v in report.items() if k != "tables"}, flush=True)
        self.assertEqual(len(tables), 23, f"Edições rejeitadas: {report['gaps']}")
        self.assertEqual(report["participation_candidates"], 470)
        self.assertEqual(report["gaps"], [])
        self.assertEqual(tables[2004]["rows"][10]["played"], 46)
        self.assertEqual(tables[2010]["rows"][18]["losses"], 21)
        self.assertEqual(tables[2004]["digest_scope"], "archived_original_bytes")
        self.assertIn("figueirense.com.br", tables[2004]["corroborating_url"])
        for year, runner_up, pts in [(2019, "Santos", 74), (2021, "Flamengo", 71)]:
            table = tables[year]
            self.assertEqual(table["source_kind"], "cbf_normalized_final_table")
            self.assertEqual(table["digest_scope"], "normalized_transcription_not_publisher_bytes")
            self.assertEqual(table["archive_gap_evidence_id"], f"rsssf-a-{year}")
            self.assertEqual(table["rows"][1]["source_club"], runner_up)
            self.assertEqual(table["rows"][1]["points"], pts)
            self.assertFalse(any(r["relegation_label"] for r in table["rows"]))
        self.assertEqual(len(tables[2003]["rows"]), 24)
        self.assertEqual(len(tables[2005]["rows"]), 22)
        self.assertEqual(tables[2007]["rows"][-1]["played"], 38)
        self.assertEqual(tables[2013]["rows"][16]["source_club"], "Portuguesa")
        self.assertEqual({r["source_club"] for r in tables[2016]["rows"] if r["played"] == 37}, {"Atlético/MG", "Chapecoense"})
        self.assertEqual(len(tables[2018]["rows"]), 20)
        self.assertEqual([r["points"] for r in tables[2025]["rows"][:4]], [79, 76, 70, 67])
        self.assertEqual(report["approved_results"], 0)
        self.assertFalse(report["ranking_authorized"])
        self.assertTrue(all(not t["approved"] for t in tables.values()))


if __name__ == "__main__":
    unittest.main()
