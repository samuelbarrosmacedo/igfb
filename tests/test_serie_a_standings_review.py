import unittest

from igfb_agent.serie_a_standings_review import build_review, parse_table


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

    def test_archive_real_tables(self):
        report = build_review()
        tables = {t["year"]: t for t in report["tables"]}
        self.assertEqual(set(tables) | {g["year"] for g in report["gaps"]},
                         set(range(2003, 2026)))
        print("SERIE_A_REVIEW", {k: v for k, v in report.items() if k != "tables"}, flush=True)
        self.assertGreaterEqual(len(tables), 19, f"Edições rejeitadas: {report['gaps']}")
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
