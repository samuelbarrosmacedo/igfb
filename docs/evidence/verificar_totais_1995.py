"""Reconstitui as campanhas de 1995 sem homologar resultados ou ajustar a fonte."""
import hashlib
import json
import re
import sys
from pathlib import Path
from collections import Counter
from zipfile import ZipFile

EXPECTED_SHA = "acb9a2fa54fa0dff3d41db56bc13f7c0a7dfe878a2cb4d021de64b007d65f76b"
CLUBS = {"Cruzeiro": ("MG", 3), "Fluminense": ("RJ", 4)}
EXPECTED = {"Cruzeiro": [(11,8,1,2,23,11,25),(12,4,2,6,17,15,14),(2,0,2,0,1,1,2)],
            "Fluminense": [(11,6,3,2,10,4,21),(12,2,7,3,9,12,13),(2,1,0,1,6,6,3)]}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def totals(rows, name):
    counter = Counter()
    for row in rows:
        gf, ga = ((row["home_goals"], row["away_goals"]) if row["home"] == name
                  else (row["away_goals"],row["home_goals"]))
        counter.update({"games":1,"wins":int(gf>ga),"draws":int(gf==ga),"losses":int(gf<ga),
                        "goals_for":gf,"goals_against":ga,"points":3*int(gf>ga)+int(gf==ga)})
    return tuple(counter[k] for k in ("games","wins","draws","losses","goals_for","goals_against","points"))

def verify(raw, identities=CLUBS):
    require(hashlib.sha256(raw).hexdigest() == EXPECTED_SHA, "Fonte não corresponde ao arquivo preservado")
    require(identities == CLUBS, "Identidades MG/RJ ou colocação candidata divergentes")
    source = raw.decode("iso-8859-1")
    rows, phase, date = [], None, None
    for line in source.splitlines():
        if line == "First Stage": phase, date = 0, None
        elif line == "Second Stage": phase, date = 1, None
        elif line == "Semi-Finals": phase, date = 2, None
        elif line == "Finals": break
        elif phase is not None:
            m = re.fullmatch(r"\[([A-Z][a-z]{2} \d+)\]", line.strip())
            if m: date = m.group(1)
            m = re.match(r"^([^\s].*?)\s+(\d+)\s*-\s*(\d+)\s+([^\[\d]+?)(?:\s+\[.*\])?$", line)
            if m:
                home, hg, ag, away = m.groups()
                home, away = home.strip(), away.strip()
                if home in CLUBS or away in CLUBS:
                    require(date is not None, "Partida sem data")
                    rows.append(dict(phase=phase, date_as_source=date, home=home, away=away,
                                     home_goals=int(hg),away_goals=int(ag)))
    require(len(rows) == len({(r["phase"],r["home"],r["away"]) for r in rows}), "Partida duplicada")
    require(len(rows) == 49, "Esperados 49 jogos únicos, incluindo confronto direto")
    result={}
    for club,(uf,placement) in identities.items():
        games=[r for r in rows if club in (r["home"],r["away"])]
        phases=[totals([r for r in games if r["phase"]==i],club) for i in range(3)]
        require(phases==EXPECTED[club], f"Campanha por fase divergente: {club}: {phases}")
        result[club]={"uf":uf,"candidate_position":placement,"phase_totals":phases,
                      "totals":totals(games,club),"accepted":False}
    return {"source_sha256":EXPECTED_SHA,"source_bytes":len(raw),"unique_matches":len(rows),
            "club_match_occurrences":50,"columns":["games","wins","draws","losses","goals_for","goals_against","points"],
            "candidates":result,"matches":rows,"organizer_classification_verified":False,
            "source_final_table_discrepancy":"Cruzeiro registra 9 derrotas na tabela retrospectiva; jogos reconstituídos indicam 8. Original preservado."}

if __name__=="__main__":
    with ZipFile(Path(sys.argv[1])) as z:
        data=z.read("br1995.bin")
    print(json.dumps(verify(data),ensure_ascii=False,indent=2))
