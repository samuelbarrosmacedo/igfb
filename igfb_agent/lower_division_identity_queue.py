"""Reconcile documentary relegation identities, without writing to the catalog."""
import json
from collections import Counter
from pathlib import Path

from . import m07_documentary_summary as historical
from .lower_division_descent_pilot import build_pilot

ROOT = Path(__file__).resolve().parents[1]
OVERLAYS = ("71", "75", "77", "79", "88", "91", "97", "01")
EXPECTED = {
    ("Guarani", "SP"): ("guarani",),
    ("Ponte Preta", "SP"): ("ponte_preta",),
    ("Paysandu", "PA"): ("paysandu",),
    ("Volta Redonda", "RJ"): ("volta_redonda",),
    ("CSA", "AL"): ("csa",),
    ("ABC", "RN"): ("abc_rn",),
    ("Ferroviário", "CE"): ("historical:ferroviario_ce",),
    ("Ferroviária", "SP"): ("historical:ferroviaria_araraquara",),
    ("Sampaio Corrêa", "MA"): ("sampaio_correa", "sampaio_correa_ma"),
}
CBF_PROFILE = "https://www.cbf.com.br/futebol-brasileiro/times/campeonato-brasileiro/"
# CBF profile coordinates, not IGFB IDs; the year is the destination edition.
PROFILE = {
    ("Ituano", "SP"): ("c", 2025, "20281"),
    ("Brusque", "SC"): ("c", 2025, "63843"),
    ("Aparecidense", "GO"): ("d", 2025, "21889"),
    ("São José", "RS"): ("d", 2025, "20319"),
    ("Amazonas SAF", "AM"): ("c", 2026, "64052"),
    ("Retrô", "PE"): ("d", 2026, "55531"),
    ("Tombense", "MG"): ("d", 2026, "34027"),
    ("Sampaio Corrêa", "MA"): ("d", 2025, "20056"),
}
EDITORIAL_IDS = {
    ("Ituano", "SP"): "ituano",
    ("Brusque", "SC"): "brusque",
    ("Aparecidense", "GO"): "aparecidense",
    ("São José", "RS"): "sao_jose_rs",
    ("Amazonas SAF", "AM"): "amazonas_saf",
    ("Retrô", "PE"): "retro_pe",
    ("Tombense", "MG"): "tombense",
}
SAMPAIO_MA = "https://www.sampaiocorreafc.com.br/transparencia/"
SAMPAIO_RJ = "https://servicos.fferj.com.br/ClubesLigas/ViewTeam?alias=171"
SAMPAIO_SAF = ("https://www.sampaiocorreafc.com.br/wp-content/uploads/2022/06/"
               "Estatuto-Social-SAF-SAMPAIO-CORREA.pdf#page=1")


def _historical_rows():
    for suffix in OVERLAYS:
        report = getattr(historical, "overlay_" + suffix)()
        yield from report["rows"]
        yield from report.get("proposals", ())


def _evidence(rows, club_id, uf):
    matched = [row for row in rows if row.get("source_uf") == uf
               and club_id in (row.get("club_id"), row.get("club_id_candidate"))]
    direct = {url for row in matched
              for url in (row.get("identity_evidence_url"), row.get("identity_source_url")) if url}
    found = sorted(direct or {row["source_url"] for row in matched if row.get("source_url")})
    if not found:
        raise ValueError(f"Identidade {club_id}/{uf} sem evidência no acervo")
    return tuple(found)


def build_queue():
    evidence = tuple(_historical_rows())
    catalog = json.loads((ROOT / "config/observatory.json").read_text(encoding="utf-8"))
    registered = {c["id"]: c for c in catalog["clubs"]}
    rows = []
    seen = set()
    for r in build_pilot(2024) + build_pilot(2025):
        key = (r["club"], r["uf"])
        if key in seen:
            raise ValueError(f"Identidade duplicada no recorte atual: {key!r}")
        seen.add(key)
        options = EXPECTED.get(key, ())
        if len(options) > 1:
            status = "colisão interna"
        elif options and options[0] in registered:
            status = "ID no catálogo"
            if registered[options[0]].get("state") not in (r["uf"], None):
                raise ValueError(f"UF incompatível no catálogo: {key!r}")
        elif options:
            status = "proposta interna"
        else:
            status = "sem vínculo localizado"
        sources = [_evidence(evidence, club_id, r["uf"])[0] for club_id in options]
        editorial_id = EDITORIAL_IDS.get(key)
        if editorial_id:
            card = registered.get(editorial_id)
            if card is None or card.get("state") != r["uf"] or not card.get("identity_source_ids"):
                raise ValueError(f"Ficha editorial incompatível: {key!r}")
            status = "ficha editorial nova"
        disambiguation = None
        profile = PROFILE.get(key)
        if profile:
            division, year, cbf_id = profile
            if (division, year) != (r["destination"].lower(), r["destination_year"]):
                raise ValueError(f"Ficha CBF não aponta para a divisão de destino: {key!r}")
            sources.append(CBF_PROFILE + f"serie-{division}/{year}/{cbf_id}")
        if key == ("São José", "RS"):
            disambiguation = "Porto Alegre-RS; não vincular ao São José dos Campos-SP"
            sources.append(_evidence(evidence, "historical:sao_jose_sp", "SP")[0])
        elif key == ("Sampaio Corrêa", "MA"):
            disambiguation = ("As duas chaves apontam para o clube de São Luís-MA. Preservar os IDs antigos: "
                              "a equivalência é documental, não uma fusão; o clube de Saquarema-RJ é outro. "
                              "A SAF tem pessoa jurídica distinta.")
            sources.extend([SAMPAIO_MA, SAMPAIO_RJ, SAMPAIO_SAF])
        rows.append(dict(year=r["event_year"], club=r["club"], uf=r["uf"], status=status,
                         options=options, sources=tuple(dict.fromkeys(sources or [r["presence"]])),
                         note=disambiguation, cbf_id=profile[2] if profile else None, editorial_id=editorial_id,
                         documented_aliases=options if key == ("Sampaio Corrêa", "MA") else ()))
    if len({r["cbf_id"] for r in rows if r["cbf_id"]}) != len(PROFILE):
        raise ValueError("Referências das fichas CBF ausentes ou duplicadas")
    if not EXPECTED.keys() <= seen:
        raise ValueError("Proposta histórica fora do lote")
    return rows


def render_queue(rows):
    counts = Counter(r["status"] for r in rows)
    lines = [
        "# IGFB | Identidades no piloto de rebaixamentos de 2024–2025",
        "",
        f"{len(rows)} registros: {counts['ID no catálogo']} com ID anterior no catálogo, "
        f"{counts['proposta interna']} propostas internas, {counts['colisão interna']} colisão e "
        f"{counts['ficha editorial nova']} novas fichas de consulta.",
        "O catálogo de consulta não homologa rebaixamentos nem altera pontuação.",
        "As sete fichas novas citam a CBF. A chave de fonte não foi reutilizada como ID do IGFB.",
        "A equivalência documental das duas chaves maranhenses não altera os registros históricos nem o catálogo.",
        "",
        "| Ano | Clube | Situação | Chaves existentes | Ficha CBF | Evidência | Observação |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        options = ", ".join(f"`{i}`" for i in r["options"]) or (f"`{r['editorial_id']}`" if r["editorial_id"] else "—")
        sources = ", ".join(f"[Fonte {i}]({url})" for i, url in enumerate(r["sources"], 1))
        cbf_id = r["cbf_id"] or "—"
        lines.append(f"| {r['year']} | {r['club']}-{r['uf']} | {r['status']} | {options} | {cbf_id} | {sources} | {r['note'] or '—'} |")
    return "\n".join(lines + ["", "Reprodução: `python -m igfb_agent.lower_division_identity_queue`.", ""])


if __name__ == "__main__":
    print(render_queue(build_queue()), end="")
