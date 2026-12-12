from collections import Counter
from pathlib import Path
import unittest
from unittest.mock import patch

from igfb_agent.lower_division_identity_queue import (
    _LATEST_CBF_CODES, build_queue, build_registry_audit, render_queue, render_registry_audit,
)


class LowerDivisionIdentityQueueTest(unittest.TestCase):
    def test_evidence_buckets_and_conflicts(self):
        rows = build_queue()
        self.assertEqual(Counter(r["status"] for r in rows),
                         {"ID no catálogo": 3, "proposta interna": 2, "colisão interna": 1,
                          "ficha editorial nova": 10})
        by_name = {r["club"]: r for r in rows}
        self.assertEqual(by_name["ABC"]["cbf_id"], "20042")
        self.assertEqual(by_name["ABC"]["editorial_id"], "abc_rn")
        self.assertEqual(by_name["Guarani"]["options"], ("guarani",))
        self.assertEqual(by_name["Paysandu"]["status"], "proposta interna")
        self.assertIn("vínculo esportivo permanece candidato", by_name["Paysandu"]["note"])
        self.assertEqual(by_name["Sampaio Corrêa"]["options"], ("sampaio_correa", "sampaio_correa_ma"))
        self.assertEqual(by_name["São José"]["uf"], "RS")
        self.assertEqual(by_name["São José"]["options"], ())
        self.assertEqual(by_name["São José"]["editorial_id"], "sao_jose_rs")
        self.assertIn("não vincular", by_name["São José"]["note"])
        self.assertNotEqual(by_name["Ferroviária"]["options"], by_name["Ferroviário"]["options"])
        self.assertTrue(all(r["sources"] for r in rows))
        self.assertTrue(all(r["cbf_id"] for r in rows if r["status"] == "ficha editorial nova"))
        self.assertEqual(by_name["Sampaio Corrêa"]["documented_aliases"],
                         ("sampaio_correa", "sampaio_correa_ma"))
        self.assertNotEqual(by_name["Sampaio Corrêa"]["cbf_id"], by_name["São José"]["cbf_id"])
        self.assertFalse(any(r["documented_aliases"] for r in rows if r["club"] != "Sampaio Corrêa"))
        self.assertEqual(len({(r["year"], r["club"], r["uf"]) for r in rows}), 16)

    def test_versioned_queue(self):
        root = Path(__file__).resolve().parents[1]
        report = root / "docs/evidence/IDENTIDADES_DESCENSOS_B_C_D_2024_2025.md"
        self.assertEqual(render_queue(build_queue()), report.read_text(encoding="utf-8"))

    def test_editorial_cards_are_sourced_without_sporting_approval(self):
        from igfb_agent.public_export import build_public_data
        data = build_public_data(current_year=2026)
        clubs = {c["id"]: c for c in data["clubs.json"]["clubs"]}
        sources = {s["id"]: s for s in data["observatory.json"]["sources"]}
        new_ids = set()
        for row in build_queue():
            if not row["editorial_id"]:
                continue
            club = clubs[row["editorial_id"]]
            new_ids.add(club["id"])
            source_id, = club["identity_source_ids"]
            self.assertEqual(sources[source_id]["publisher"], "CBF")
            self.assertEqual(club["state"], row["uf"])
            self.assertTrue(all(club[k] is None for k in ("crest", "titles", "score", "relegations", "participations")))
        self.assertEqual(len(new_ids), 10)
        self.assertTrue({"abc_rn", "ferroviaria_sp", "volta_redonda"} <= new_ids)
        self.assertEqual(clubs["ferroviaria_sp"]["city"], "Araraquara")
        self.assertEqual(clubs["volta_redonda"]["city"], "Volta Redonda")
        self.assertEqual(clubs["abc_rn"]["city"], "Natal")
        self.assertEqual(data["manifest.json"]["approved_results"], 54)
        self.assertEqual(data["ranking.json"]["ranking"], [])
        self.assertFalse(data["ranking.json"]["publication_authorized"])

    def test_consolidated_registry_has_32_events_without_canonical_merge(self):
        rows = build_registry_audit()
        names = Counter((r["club"], r["uf"]) for r in rows)
        self.assertEqual(Counter(names.values()), {1: 20, 2: 6})
        self.assertEqual(len(rows), 32)
        self.assertEqual([(r["year"], r["club"], r["start"], r["end"])
                          for r in rows if r["reference"]],
                         [(2023, "Londrina", "20069", "62726"), (2023, "América", "20030", "62025"),
                          (2024, "Brusque", "20233", "63843")])
        self.assertEqual(len({r["start"] for r in rows if r["club"] in
                              {"Operário Ferroviário", "Ferroviária", "Ferroviário"}}), 3)
        self.assertFalse(any("club_id" in r or not r["destination_table"] for r in rows))
        root = Path(__file__).resolve().parents[1]
        report = root / "docs/evidence/CADASTROS_DESCENSOS_B_C_D_2022_2025.md"
        self.assertEqual(render_registry_audit(rows), report.read_text(encoding="utf-8"))

    def test_registry_fails_closed_for_unknown_transition_and_collision(self):
        first, *rest = _LATEST_CBF_CODES[2025, "B"]
        with patch.dict(_LATEST_CBF_CODES, {(2025, "B"): ((first[0], "90000"), *rest)}):
            with self.assertRaisesRegex(ValueError, "sem evidência"):
                build_registry_audit()
        with patch.dict(_LATEST_CBF_CODES, {(2025, "B"): (("20091", "20091"), *rest)}):
            with self.assertRaisesRegex(ValueError, "clubes distintos"):
                build_registry_audit()
