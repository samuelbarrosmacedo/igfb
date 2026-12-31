"""Check 2016 REC Annex A against the 2015 candidate receipt, with no repository or ranking edits."""
import sys, hashlib, json, pathlib, re, subprocess
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def run(folder,base,receipt):
    assert sha(base)=="4416f5a39e8c2907b379c04b90d12fb47a7cb946f139143c441e92231cff7fe1"
    data=json.loads(receipt.read_text())
    assert data["base_candidate_receipt_sha256"]==sha(base)
    old=json.loads(base.read_text())
    refs={}
    for f,src in data["destination_regulations"].items():
        p=folder/f
        assert sha(p)==src["sha256"]
        pgs=src["pages"]
        refs[f]=subprocess.check_output(["pdftotext","-layout","-f",str(pgs[0]),"-l",str(pgs[-1]),str(p),"-"],text=True)
    a={(r["club"],r["uf"]):r for r in old["rows"]}
    assert len(a)==len(data["rows"])==8
    seen=set()
    for r in data["rows"]:
        k=r["club"],r["uf"]
        assert k not in seen and k in a;seen.add(k)
        src="C16_REC.pdf" if a[k]["competition"]=="relegation_b_c" else "D16_REC.pdf"
        origin="Série B" if src=="C16_REC.pdf" else "Série C/2015"
        assert r["origin_in_annex"]==origin and r["scope"]=="candidate_only"
        pattern=rf'^\s*\d+\.\s+{re.escape(k[0])}\s+{k[1]}\s+{re.escape(r["official_name_in_destination_annex"])}\s+{re.escape(origin)}\s*$'
        assert len(re.findall(pattern,refs[src],re.M))==1,k
        assert r["catalogue_id_existing"]==a[k]["catalogue_id"] and r["catalogue_missing"]==(a[k]["catalogue_id"] is None)
    assert seen==set(a) and len({r["cbf_registry_id_candidate"] for r in data["rows"]})==8
    assert sum(r["catalogue_missing"] for r in data["rows"])==5
    print("PASS: 8/8 annex names and origins, 5 catalogue gaps; local candidate IDs only, no promotion.")
if __name__=="__main__":
    run(*(pathlib.Path(x) for x in sys.argv[1:]))
