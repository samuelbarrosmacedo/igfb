"""Verify historical semifinal evidence without inventing final placement rules."""
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from .serie_a_participation_1971_1972 import _archive_lines
from .serie_a_standings_review import ARCHIVE, ROOT

YEARS = {
    2000: {
        "sha256": "787d3c867dd0f4901523c93558f32994fcdf049300796cf62d0824167088fa5b",
        "heading": "Semifinals",
        "anchor": "Away goal rule applied",
        "ties": (("São Caetano", ((3, 2), (3, 1)), "Grêmio"),
                 ("Vasco da Gama", ((2, 2), (3, 1)), "Cruzeiro")),
        "heading_next": "Finals",
        "placing_lines": ("Losers of Semifinals", "3º Cruzeiro (MG)", "4º Grêmio (RS)"),
        "third": None,
        "evidence_status": "context_separate_archive_order_only",
    },
    2001: {
        "sha256": "dc5ba46cc9b5f3133603d50f9d1d1bb16ddac5e74bb68f7be0d87c88f38b2be7",
        "heading": "Semifinals",
        "anchor": "[Dec 9]",
        "ties": (("São Caetano", ((2, 1),), "Atlético-MG"),
                 ("Atlético-PR", ((3, 2),), "Fluminense")),
        "heading_next": "Finals",
        "third": None,
        "evidence_status": "semifinalists_confirmed_final_order_unresolved",
    },
    2002: {
        "sha256": "3d320024f1f90e508a5e235584e90dac5cc2a3daf872e46da36df58bebfa1a63",
        "heading": "Semi-finals",
        "anchor": "[Dec 1 and 4]",
        "ties": (("Fluminense", ((1, 0), (2, 3)), "Corinthians"),
                 ("Santos", ((3, 0), (0, 1)), "Grêmio")),
        "heading_next": "Finals",
        "placing_lines": ("berth to Grêmio, as 3rd place in the Brazilian championship.",),
        "third": "gremio",
        "evidence_status": "third_documented_fourth_not_assigned",
    },
}
SOURCES = {
    2000: ("https://www.bolanaarea.com/brasileirao_2000.htm",
           "https://www2.camara.leg.br/atividade-legislativa/comissoes/comissoes-temporarias/parlamentar-de-inquerito/51-legislatura/cpinike/notas/cpinike_250401.pdf#page=152"),
    2001: ("https://www.uol.com.br/esporte/futebol/brasileiro/2001/regulamento.htm",
           "https://www1.folha.uol.com.br/folha/esporte/2001-campeonato_brasileiro-classificacao.shtml",
           "https://ge.globo.com/espiao-estatistico/noticia/2024/08/12/como-seria-o-quadro-de-medalhas-do-brasileirao-veja-ranking.ghtml",
           "https://www.futeboldomundo.com.br/campeonatos/53/edicao?aba=cf"),
    2002: ("https://www1.folha.uol.com.br/fsp/esporte/fk0112200212.htm",
           "https://www1.folha.uol.com.br/folha/esporte/ult92u52169.shtml",
           "https://www.diariodecuiaba.com.br/esportes/fluminense-perde-o-jogo-e-a-vaga-para-a-libertadores/123154"),
}


def validate_edition(year, raw):
    meta = YEARS[year]
    digest = sha256(raw).hexdigest()
    if digest != meta["sha256"]:
        raise ValueError("Original RSSSF divergente")
    lines = _archive_lines(raw)
    start, = (i for i in range(len(lines) - 1) if lines[i:i+2] == [meta["heading"], meta["anchor"]])
    finish = lines.index(meta["heading_next"], start + 1)
    normalized = [" ".join(l.split()) for l in lines[start + 2:finish]]
    for left, scores, right in meta["ties"]:
        exact = " ".join([left, *[f"{a}-{b}" for a, b in scores], right])
        if normalized.count(exact) != 1:
            raise ValueError("Confronto semifinal não encontrado exatamente uma vez")
    placing = meta.get("placing_lines", ())
    if placing:
        pool = lines if year == 2000 else lines[start + 2:finish]
        count = sum(tuple(pool[i:i+len(placing)]) == placing for i in range(len(pool)))
        if count != 1:
            raise ValueError("Observação de colocação não confirmada no contexto esperado")
    return {"year": year, "source_sha256": digest, "ties": meta["ties"],
            "source_urls": SOURCES[year],
            "third_documented": meta["third"], "fourth_documented": None,
            "status": meta["evidence_status"]}


def build_review(root=ROOT):
    with ZipFile(Path(root) / ARCHIVE) as archive:
        editions = [validate_edition(y, archive.read(f"br{y}.bin")) for y in YEARS]
    return {"scope": "historical_placement_evidence_only", "editions": editions,
            "approved_results": 0, "ranking_authorized": False}
