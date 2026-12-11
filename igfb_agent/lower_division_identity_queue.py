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
SAO_JOSE_RS = ("https://www.cbf.com.br/futebol-brasileiro/times/"
               "campeonato-brasileiro/serie-d/2025/20319?tab=historico-de-partidas")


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
        disambiguation = None
        if key == ("São José", "RS"):
            disambiguation = "Porto Alegre-RS; não vincular ao São José dos Campos-SP"
            sources.extend([SAO_JOSE_RS, _evidence(evidence, "historical:sao_jose_sp", "SP")[0]])
        elif len(options) > 1:
            disambiguation = "São Luís-MA nos dois registros; não escolher nem fundir automaticamente"
        rows.append(dict(year=r["event_year"], club=r["club"], uf=r["uf"], status=status,
                         options=options, sources=tuple(dict.fromkeys(sources or [r["presence"]])),
                         note=disambiguation))
    if not EXPECTED.keys() <= seen:
        raise ValueError("Proposta histórica fora do lote")
    return rows


def render_queue(rows):
    counts = Counter(r["status"] for r in rows)
    lines = [
        "# IGFB | Identidades no piloto de rebaixamentos de 2024–2025",
        "",
        f"{len(rows)} registros: {counts['ID no catálogo']} com ID no catálogo, "
        f"{counts['proposta interna']} propostas internas, {counts['colisão interna']} colisão e "
        f"{counts['sem vínculo localizado']} sem vínculo localizado no acervo pesquisado.",
        "A fila não cria IDs públicos, não homologa rebaixamentos nem altera pontuação.",
        "Uma fonte de presença sem vínculo indica o próximo ponto de partida, não identidade canônica.",
        "",
        "| Ano | Clube | Situação | Chaves existentes | Evidência | Observação |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        options = ", ".join(f"`{i}`" for i in r["options"]) or "—"
        sources = ", ".join(f"[Fonte {i}]({url})" for i, url in enumerate(r["sources"], 1))
        lines.append(f"| {r['year']} | {r['club']}-{r['uf']} | {r['status']} | {options} | {sources} | {r['note'] or '—'} |")
    return "\n".join(lines + ["", "Reprodução: `python -m igfb_agent.lower_division_identity_queue`.", ""])


if __name__ == "__main__":
    print(render_queue(build_queue()), end="")
