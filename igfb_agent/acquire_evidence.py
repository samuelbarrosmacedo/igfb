"""Recupera documentos CBF em arquivo local separado, sem publicar nem homologar."""
import argparse
import hashlib
import json
import os
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

from .candidates import build_candidates
from .evidence_inventory import validate_evidence_inventory

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 5_000_000
HOSTS = {"www.cbf.com.br", "cbf.com.br"}
MEDIA = {"text/html", "application/xhtml+xml", "application/pdf"}


def _validate_url(url):
    p = urlparse(url)
    if (p.scheme != "https" or p.hostname not in HOSTS or p.username
            or p.password or p.port not in (None, 443) or p.fragment
            or not p.path or p.path == "/"):
        raise ValueError("URL documental fora do escopo CBF")
    return p


class CBFRedirects(HTTPRedirectHandler):
    """Não segue redirecionamentos a destinos externos, HTTP ou página inicial."""
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        _validate_url(newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _validate_document(data, media, final_url):
    _validate_url(final_url)
    if not isinstance(data, bytes) or not 0 < len(data) <= MAX_BYTES:
        raise ValueError("Documento vazio ou acima do limite")
    if media not in MEDIA:
        raise ValueError("Tipo de documento não aceito")
    if media == "application/pdf" and not data.startswith(b"%PDF-"):
        raise ValueError("Resposta não corresponde a PDF")
    if media != "application/pdf" and b"<html" not in data[:4096].lower():
        raise ValueError("Resposta não corresponde a HTML")
    # O formato não comprova o conteúdo histórico: revisão humana obrigatória.


def fetch_document(url):
    """Obtém os bytes da resposta, sem executar HTML ou interpretar resultados."""
    _validate_url(url)
    request = Request(url, headers={
        "User-Agent": "IGFBResearch/1.0 (historical research)",
        "Accept": "text/html,application/xhtml+xml,application/pdf",
        "Accept-Encoding": "identity",
    })
    with build_opener(CBFRedirects()).open(request, timeout=25) as response:
        if response.status != 200:
            raise ValueError("Resposta HTTP diferente de 200")
        media = response.headers.get_content_type()
        final_url = response.geturl()
        _validate_url(final_url)
        if response.headers.get("Content-Encoding", "identity").lower() != "identity":
            raise ValueError("Codificação de transporte não suportada")
        data = response.read(MAX_BYTES + 1)
    _validate_document(data, media, final_url)
    return data, media, final_url


def _atomic_write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
        temp = Path(handle.name)
        try:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        except BaseException:
            temp.unlink(missing_ok=True)
            raise
    try:
        os.replace(temp, path)
    finally:
        temp.unlink(missing_ok=True)


def archive_source(source_id, archive_root, *, allow_local_copy=False,
                   candidates=None, fetch=fetch_document, now=None):
    """Arquiva uma fonte conhecida; um documento pode corresponder a vários anos.

    A autorização local não concede licença de redistribuição. Não escreve no
    repositório público. O inventário resultante é separado e não homologa fatos.
    """
    if allow_local_copy is not True:
        raise ValueError("Confirme as condições de uso antes da cópia local")
    root = Path(archive_root).expanduser().resolve()
    if root == ROOT or root.is_relative_to(ROOT):
        raise ValueError("O arquivo local deve ficar fora do checkout do IGFB")
    records = tuple(build_candidates() if candidates is None else candidates)
    selected = [r for r in records if r["source_id"] == source_id]
    if not selected:
        raise ValueError("Fonte não cadastrada")
    urls = {r["source_url"] for r in selected}
    if len(urls) != 1:
        raise ValueError("Fonte com URLs conflitantes")
    url = urls.pop()
    _validate_url(url)
    if any(r.get("approved") is not False or
           r.get("status") != "candidate_requires_review" or
           type(r["year"]) is not int or not 1971 <= r["year"] <= 2025 or
           r["edition_id"] != f"brasileirao:{r['year']}" for r in selected):
        raise ValueError("Candidato fora do recorte ou estado permitido")
    inventory_path = root / "evidence_inventory.json"
    if inventory_path.is_symlink() or (root / "documents").is_symlink():
        raise ValueError("Arquivo local não aceita links simbólicos")
    inventory = (json.loads(inventory_path.read_text(encoding="utf-8"))
                 if inventory_path.exists() else
                 {"schema_version": 1, "status": "local_archive_pending_review", "evidence": []})
    validate_evidence_inventory(inventory, root)
    known = {(r["source_id"], r["year"], r["source_url"]) for r in records}
    if any((e["source_id"], e["year"], e["source_url"]) not in known
           for e in inventory["evidence"]):
        raise ValueError("Inventário contém evidências sem pista correspondente")
    data, media, final_url = fetch(url)
    _validate_document(data, media, final_url)
    retrieved = now if now is not None else datetime.now(timezone.utc)
    if retrieved.tzinfo is None or retrieved.utcoffset() is None:
        raise ValueError("Data de recuperação deve conter fuso horário")
    digest = hashlib.sha256(data).hexdigest()
    relative = f"documents/{digest}.bin"
    target = root / relative
    if target.is_symlink():
        raise ValueError("Documento não pode ser link simbólico")
    entries = list(inventory["evidence"])
    seen = {e["evidence_id"] for e in entries}
    added = 0
    for year in sorted({r["year"] for r in selected}):
        eid = f"{source_id}:{year}:{digest}"
        if eid in seen:
            continue
        entries.append({
            "evidence_id": eid, "file": relative, "sha256": digest,
            "source_id": source_id, "source_url": url,
            "retrieved_url": final_url, "media_type": media,
            "year": year, "edition_id": f"brasileirao:{year}",
            "retrieved_at": retrieved.isoformat(), "approved": False,
            "review_status": "pending_content_review",
        })
        seen.add(eid)
        added += 1
    if target.exists():
        if hashlib.sha256(target.read_bytes()).hexdigest() != digest:
            raise ValueError("Arquivo local existente com hash divergente")
    else:
        _atomic_write(target, data)
    updated = {**inventory, "evidence": entries}
    report = validate_evidence_inventory(updated, root)
    if added:
        _atomic_write(inventory_path,
                      (json.dumps(updated, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    return {
        "source_id": source_id, "sha256": digest, "bytes": len(data),
        "new_entries": added, "verified_archives": report["verified_archives"],
        "unique_documents": len({e["sha256"] for e in entries}),
        "seasons_with_archives": len({e["year"] for e in entries}),
        "approved_results": 0, "inventory": str(inventory_path),
        "warning": "Bytes recuperados não comprovam a afirmação histórica; revisão pendente.",
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source_id", help="ID exato em historical_source_leads.json")
    parser.add_argument("--archive-root", required=True, help="Diretório local fora do checkout")
    parser.add_argument("--allow-local-copy", action="store_true",
                        help="Confirma que as condições de uso permitem a cópia local")
    args = parser.parse_args(argv)
    print(json.dumps(archive_source(args.source_id, args.archive_root,
                                    allow_local_copy=args.allow_local_copy),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
