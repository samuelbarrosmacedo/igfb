import unittest
from zipfile import ZipFile

from igfb_agent.copa_joao_havelange_2000_review import ARCHIVE, CLUBS, LOWER, MEMBER, ROOT, build_review, review_lines
from igfb_agent.serie_a_participation_1971_1972 import _archive_lines


class CopaJoaoHavelange2000Test(unittest.TestCase):
    def setUp(self):
        with ZipFile(ROOT / ARCHIVE) as z:
            self.lines = _archive_lines(z.read(MEMBER))
        self.ids = {c[3] for c in CLUBS if c[3]} | {c[1] for c in LOWER.values() if c[1]}

    def test_independent_roles_and_witnesses(self):
        r = build_review()
        blue, eighth = r["blue_phase_candidates"], r["overall_round_of_16_candidates"]
        self.assertEqual((len(blue), r["blue_phase_numeric_fixtures"]), (25, 300))
        self.assertTrue(all(c["numeric_fixtures"] == 24 for c in blue))
        self.assertEqual(len(eighth), 16)
        self.assertEqual(len(r["overall_round_of_16_ties"]), 8)
        self.assertEqual(r["overall_round_of_16_origins"], {"azul": 12, "amarelo": 3, "verde_branco": 1})
        self.assertEqual({p["role"] for p in blue + eighth},
                         {"blue_phase_documentary_participant", "overall_round_of_16_documentary_participant"})
        self.assertTrue(all(not p["approved"] for p in blue + eighth))
        self.assertIs(r["ordinary_participation_rollup_authorized"], False)
        self.assertIs(r["ranking_authorized"], False)
        self.assertFalse(set(("Remo", "São Caetano", "Paraná", "Malutrom"))
                         & set(p["match_name"] for p in blue))

    def test_exact_lower_module_members(self):
        r = build_review()
        origin = {c["match_name"]: (c["module_origin"], c["club_id"], bool(c["module_source_fixture"]))
                  for c in r["overall_round_of_16_candidates"] if c["module_origin"] != "azul"}
        self.assertEqual(origin, {"Paraná": ("amarelo", None, True), "Remo": ("amarelo", None, True),
                                  "São Caetano": ("amarelo", "sao_caetano", True),
                                  "Malutrom": ("verde_branco", None, True)})

    def test_duplicate_fixture_and_changed_alias_rejected(self):
        for original, change in (("Vitória            4-1  Palmeiras", "Vasco da Gama 4-1 Sport"),
                                 ("América-MG         0-1  Gama", "América-RN 0-1 Gama")):
            lines = [change if s == original else s for s in self.lines]
            with self.assertRaisesRegex(ValueError, "Par Azul"):
                review_lines(lines, self.ids)

    def test_second_table_and_lower_path_guard(self):
        lines = self.lines.copy()
        idx = max(i for i, s in enumerate(lines[:lines.index("Yellow Module")]) if s.startswith("1.Cruzeiro"))
        lines[idx] = lines[idx].replace("24", "23", 1)
        with self.assertRaisesRegex(ValueError, "duas tabelas"):
            review_lines(lines, self.ids)
        lines = self.lines.copy()
        lines.remove(LOWER["Malutrom"][2])
        with self.assertRaisesRegex(ValueError, "módulo de origem"):
            review_lines(lines, self.ids)

    def test_eighth_exact_result_and_quarters_excluded(self):
        lines = [s.replace("Paraná             1-1   3-0  Goiás", "Paraná 1-1 2-0 Goiás") for s in self.lines]
        with self.assertRaisesRegex(ValueError, "Oitavas"):
            review_lines(lines, self.ids)
        end = self.lines.index("Quarterfinals")
        self.assertEqual(review_lines(self.lines, self.ids), review_lines(self.lines[:end + 1], self.ids))
