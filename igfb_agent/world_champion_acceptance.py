"""World titles: documented internal acceptance, isolated from scoring."""
import hashlib
from html import unescape
import json
from pathlib import Path
import re

from .world_champion_review import ROOT, build_review

# Match facts transcribed from independent contemporary/archival records.
# The optional source verification replays against separately downloaded HTML,
# without checking copyrighted pages into the repository.
ROWS = (
    ("intercontinental:1981", "flamengo", "Liverpool", (3, 0), None, "fla", "rsssf",
     r"1981.{0,180}world title against Liverpool in Tokyo", r"1981 13/12/81 Tokyo Flamengo 3-0 Liverpool"),
    ("intercontinental:1983", "gremio", "Hamburger SV", (2, 1), None, "gremio", "rsssf",
     r"1983.{0,100}2-1 defeat of Hamburg in the Intercontinental", r"1983 11/12/83 Tokyo Grêmio 2-1 Hamburger SV"),
    ("intercontinental:1992", "sao_paulo", "Barcelona", (2, 1), None, "spfc", "rsssf",
     r"Mundial de\s*1992 2×1 Barcelona", r"1992 13/12/92 Tokyo São Paulo 2-1 Barcelona"),
    ("intercontinental:1993", "sao_paulo", "Milan", (3, 2), None, "spfc", "rsssf",
     r"Mundial de\s*1993 3×2 Milan", r"1993 12/12/93 Tokyo São Paulo 3-2 Milan"),
    ("mundial_fifa:2000", "corinthians", "Vasco da Gama", (0, 0), (4, 3), "winners", "r00",
     r"2000: Corinthians", r"Final .{0,80}Vasco da Gama - Corinthians 0-0 \[3-4 pen\]"),
    ("mundial_fifa:2005", "sao_paulo", "Liverpool", (1, 0), None, "winners", "r05",
     r"2005: Sao Paulo", r"Final 2005-12-18 .{0,50}São Paulo 1-0 Liverpool"),
    ("mundial_fifa:2006", "internacional", "Barcelona", (1, 0), None, "winners", "r06",
     r"2006: Internacional", r"Final 17-12-06 .{0,40}Internacional 1-0 Barcelona"),
    ("mundial_fifa:2012", "corinthians", "Chelsea", (1, 0), None, "winners", "r12",
     r"2012: Corinthians", r"Final .{0,100}16-12-12 .{0,40}Corinthians 1-0 Chelsea"),
)
# Entries are URL and SHA-256 of bytes observed on 2026-12-11.
SOURCES = {
    "rsssf": ("https://www.rsssf.org/tablest/toyota.html", "2099e7a9d2b151ff7ffc90ecb8284566c8a7e058cdd79169b94f64b3f00e18b0"),
    "fla": ("https://gol.conmebol.com/libertadores/en/news/flamengo-look-extend-their-golden-era-conmebol-libertadores", "75fccc291df9c2c9ef5f37f36a3a5f51b41757fbddab9805095a5364db5b1acc"),
    "gremio": ("https://inside.fifa.com/en/tournaments/mens/clubworldcup/uae2017/news/renato-gaucho-bringing-belief-to-gremio-2920869", "76dd39789635bdee0c6c0ecc73eaf6c710d5d25efddf93ad8b048dcfd98e458a"),
    "spfc": ("https://www.saopaulofc.net/enciclopedia-os-titulos-em-detalhes/", "c03ec57538ce0d99a6c5fb7da4b2b88a8f1a3a8211219b406d57c021c5930c76"),
    "winners": ("https://inside.fifa.com/organisation/president/news/fifa-president-says-football-must-embrace-the-entire-world-during-fifa-club", "766007876d78ade1ec6e26fce3de86b820f65687df734de55f6692f6043496f0"),
    "r00": ("https://www.rsssf.org/tablesf/fifa-wcc00.html", "26388b911556c3206719a41e707cf0a77448e689bac162c5ccbc836f0bedefe5"),
    "r05": ("https://www.rsssf.org/tablesf/fifa-wcc05.html", "506bd79f48179a5bb4abe3f5ecba75f1e13987bba5863741e5965a02e527cd1a"),
    "r06": ("https://www.rsssf.org/tablesf/fifa-wcc06.html", "3cb74bfef6a7ce5f0295ac1230287fef846bbf0ab1ec00bcb4cb86473cf33bdf"),
    "r12": ("https://www.rsssf.org/tablesf/fifa-wcc2012.html", "f68b8d6944be55c458b9d98874ada0156d6d7a82976b95d1df17eab7dcd94c6b"),
}


def load_accepted_world_titles(root=ROOT, *, source_dir=None, rows=ROWS):
    candidates = {r["edition_id"]: r for r in build_review(root)["candidates"]}
    observed = {}
    source_text = {}
    if source_dir is not None:
        for key, (_, digest) in SOURCES.items():
            raw = (Path(source_dir) / key).read_bytes()
            if hashlib.sha256(raw).hexdigest() != digest:
                raise ValueError(f"Hash da fonte divergente: {key}")
            html = raw.decode("latin-1" if key in {"rsssf", "r00", "r05", "r06", "r12"} else "utf-8")
            html = re.sub(r"<(?:script|style)\b[^>]*>.*?</(?:script|style)\s*>", " ", html, flags=re.S | re.I)
            source_text[key] = " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())
    for edition, club, opponent, score, shootout, official, independent, official_rx, independent_rx in rows:
        claim = candidates.get(edition)
        if edition in observed or not claim or club != claim["club_id"]:
            raise ValueError("Edição duplicada, ausente ou com clube divergente")
        if official not in {"fla", "gremio", "spfc", "winners"} or independent not in {"rsssf", "r00", "r05", "r06", "r12"}:
            raise ValueError("Aceite exige fonte institucional e arquivo independente")
        if source_text and (not re.search(official_rx, source_text[official], re.I)
                            or not re.search(independent_rx, source_text[independent], re.I)):
            raise ValueError(f"Fato não reproduzido nas duas fontes: {edition}")
        if (score[0] < score[1] or (score[0] == score[1]) != (shootout is not None)
                or (shootout is not None and shootout[0] <= shootout[1])):
            raise ValueError("Forma da vitória inválida")
        context = claim["final_context"]
        if context is not None and (context["opponent"] != opponent or tuple(context["score_final"]) != score):
            raise ValueError("Final clássica diverge da pesquisa")
        observed[edition] = dict(edition_id=edition, club_id=club, competition=claim["competition"],
                                 outcome="champion", opponent=opponent, score=score, penalties=shootout,
                                 source_ids=(official, independent), state="accepted_documentary_internal")
    if set(observed) != set(candidates):
        raise ValueError("Denominador de oito títulos não fechou")
    return list(observed.values())


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir")
    args = parser.parse_args()
    print(json.dumps(load_accepted_world_titles(source_dir=args.source_dir), ensure_ascii=False, indent=2))
