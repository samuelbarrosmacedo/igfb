"""Confronto factual de papéis do CRFB: corroboração, não homologação."""
from pathlib import Path
import json
from .serie_a_placement_1971_1993_review import ROOT, YEARS, verify_receipt
from .serie_a_placement_1998_acceptance import load_accepted_1998_placements

SOURCE = "https://acervo.museudofutebol.org.br/campeonatos/campeonato-brasileiro/"
RECEIPT = "docs/evidence/serie-a-colocacoes-crfb-confronto.json"
# Fatos consultados em 01/01/2027, não transcrição da página/obra.
# O catálogo usa papéis específicos por edição; identidades já são do IGFB.
PAIRS = {
    1971: ("botafogo", None),
    1972: ("internacional", "corinthians"),
    1973: ("cruzeiro", "internacional"),
    1974: ("santos", "internacional"),
    1975: ("fluminense", "santa_cruz"),
    1976: ("atletico_mg", "fluminense"),
    1977: ("operario_campo_grande", "londrina"),
    1978: ("internacional", "vasco"),
    1979: ("coritiba", "palmeiras"),
    1980: ("internacional", "coritiba"),
    1981: ("ponte_preta", "botafogo"),
    1982: ("atletico_mg", "athletico_pr"),
    1983: ("atletico_mg", "athletico_pr"),
    1984: ("gremio", "corinthians"),
    1985: ("brasil_pelotas", "atletico_mg"),
    1986: ("atletico_mg", "america_gb"),
    1988: ("fluminense", "gremio"),
    1989: ("cruzeiro", "botafogo"),
    1990: ("gremio", "bahia"),
    1991: ("atletico_mg", "fluminense"),
    1992: ("vasco", "bragantino"),
    1993: ("corinthians", "sao_paulo"),
}
CONTROL = ("santos", "portuguesa")


def compare(year, source_pair, archived):
    if year == 1975:
        if len(set(source_pair)) != 2 or set(source_pair) != set(archived["archive_semifinal_losers"]):
            raise ValueError("Semifinalistas do arquivo não coincidem")
        return "order_only_in_retrospective_sources"
    archive_pair = tuple(row["club_candidate"] for row in archived["archive_rows"][2:])
    if source_pair == archive_pair:
        return "matches_archive_order"
    if source_pair[0] == archive_pair[0] and source_pair[1] is None:
        return "third_only_in_crfb"
    return "conflict_blocked"


def build_crosscheck(root=ROOT):
    root = Path(root)
    archived = {e["year"]: e for e in verify_receipt(root)["editions"]}
    if set(PAIRS) != set(YEARS):
        raise ValueError("Escopo de consulta inesperado")
    accepted = tuple(r.club for r in load_accepted_1998_placements(root))
    if accepted != CONTROL:
        raise ValueError("Controle de 1998 diverge do aceite baseado na regra")
    rows=[]
    for year in YEARS:
        row=archived[year]
        status=compare(year, PAIRS[year], row)
        rows.append({"year":year, "source":f"https://acervo.museudofutebol.org.br/campeonatos/campeonato-brasileiro-de-{year}/",
                     "role_candidates":list(PAIRS[year]), "archive_sha256":row["archive_sha256"],
                     "status":status})
    from collections import Counter
    counts=Counter(r["status"] for r in rows)
    if dict(counts)!={"third_only_in_crfb":1,"matches_archive_order":19,
                      "order_only_in_retrospective_sources":1,"conflict_blocked":1}:
        raise ValueError("Cobertura/discordâncias da revisão mudaram")
    return {"scope":"crfb_candidate_corrobation_not_acceptance",
            "date":"2027-01-01","index":SOURCE,"independence":"not_established",
            "editions":rows,"counts":dict(counts),
            "control_1998":{"source":"https://acervo.museudofutebol.org.br/campeonatos/campeonato-brasileiro-de-1998/",
            "role_candidates":list(CONTROL),"matches_accepted_rule":True},
            "approved_results":0,"ranking_authorized":False}


def verify_crosscheck(root=ROOT):
    result=build_crosscheck(root)
    if json.loads((Path(root)/RECEIPT).read_text()) != result:
        raise ValueError("Recibo de confronto não reproduzido")
    return result
