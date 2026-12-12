from hashlib import sha256
from html import escape
import unittest

from igfb_agent.cbf_final_table_audit import audit_capture
from igfb_agent.serie_a_standings_review import CBF_FINAL_ROWS


def capture(rows):
    header = "<thead><tr><th>Classificação</th>" + "".join(
        f"<th>{name}<span>Ajuda</span></th>" for name in ("PTS", "J", "V", "E", "D", "GP", "GC", "SG")
    ) + "</tr></thead>"
    body = "".join(
        f'<tr><td><strong>{rank}</strong><span>0</span><a><strong>{escape(club)}</strong></a></td>'
        + "".join(f"<td>{n}</td>" for n in nums) + "<td>0</td></tr>"
        for rank, club, *nums in rows
    )
    return f"<table>{header}<tbody>{body}</tbody></table>".encode()


class CBFFinalTableAuditTests(unittest.TestCase):
    def test_wrappers_change_capture_hash_not_normalized_data(self):
        for year, rows in CBF_FINAL_ROWS.items():
            payload = capture(rows)
            wrapper = b"<table><tr><th>Jogador</th></tr></table>"
            report = audit_capture(year, payload)
            wrapped = audit_capture(year, wrapper + payload)
            self.assertEqual(report["capture_sha256"], sha256(payload).hexdigest())
            self.assertNotEqual(report["capture_sha256"], wrapped["capture_sha256"])
            self.assertEqual(report["normalized_rows_sha256"], wrapped["normalized_rows_sha256"])
            self.assertEqual(report["rows_matched"], 20)
            self.assertIs(report["approved"], False)
            self.assertIs(report["ranking_authorized"], False)

    def test_rejects_partial_duplicate_and_wrong_columns(self):
        rows = CBF_FINAL_ROWS[2019]
        with self.assertRaisesRegex(ValueError, "parcial"):
            audit_capture(2019, capture(rows[:-1]))
        with self.assertRaisesRegex(ValueError, "ausente ou ambígua"):
            audit_capture(2019, capture(rows) * 2)
        with self.assertRaisesRegex(ValueError, "Colunas"):
            audit_capture(2019, capture(rows).replace(b">PTS<", b">POINTS<"))

    def test_reports_mismatched_values_and_club_label(self):
        rows = list(CBF_FINAL_ROWS[2019])
        rank, club, points, *rest = rows[0]
        rows[0] = (rank, f"{club} RJ", points - 1, *rest)
        with self.assertRaisesRegex(ValueError, "2019, posição 1: divergência em clube, PTS"):
            audit_capture(2019, capture(rows))
