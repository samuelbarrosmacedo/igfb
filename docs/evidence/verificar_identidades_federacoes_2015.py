"""Check five regional federation identity sources; never writes catalog or accepts results."""
import hashlib
import html
import json
from pathlib import Path
import re
import subprocess
import sys
import unicodedata

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def normalized(s):
    return ' '.join(unicodedata.normalize('NFC', s).casefold().split())

def source_text(path):
    if path.suffix == '.pdf':
        return subprocess.check_output(['pdftotext','-layout',str(path),'-'], text=True)
    return html.unescape(re.sub(r'<[^>]*>', ' ', path.read_text(encoding='utf-8', errors='replace')))

def verify(source_dir, prior, receipt, repo):
    d=json.loads(receipt.read_text())
    assert sha(prior)==d['destination_receipt_sha256']
    earlier=json.loads(prior.read_text())
    missing={r['club']:r for r in earlier['rows'] if r['catalogue_missing']}
    assert len(missing)==5 and len(d['rows'])==5
    catalogue=repo/'config/observatory.json'
    assert sha(catalogue)==d['catalog_sha256']
    clubs=json.loads(catalogue.read_text())['clubs']
    ids={c['id'] for c in clubs}
    assert {r['club'] for r in d['rows']}==set(missing)
    assert len({r['cbf_registry_id_candidate'] for r in d['rows']})==5
    for r in d['rows']:
        old=missing[r['club']]
        assert all(r[k]==old[k] for k in ('club','uf','cbf_registry_id_candidate'))
        path=source_dir/r['file']
        assert sha(path)==r['sha256'],r['club']
        text=normalized(source_text(path))
        for anchor in r['anchors']:
            assert normalized(anchor) in text,(r['club'],anchor)
        assert r['candidate_id'] not in ids and r['status']=='candidate_only'
        if r['historical_precedent']:
            hist=repo/r['historical_precedent']['path']
            assert sha(hist)==r['historical_precedent']['sha256']
            assert r['historical_precedent']['anchor'] in hist.read_text()
    assert sum(bool(r['historical_precedent']) for r in d['rows'])==1
    print('PASS: five regional identity anchors; one prior scoped internal candidate; zero canonical changes.')
if __name__=='__main__':
    verify(*map(Path,sys.argv[1:]))
