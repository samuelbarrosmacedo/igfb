"""Inventário verificável de evidências arquivadas, sem homologação automática."""
import hashlib
import json
from zipfile import ZipFile, BadZipFile
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

def validate_evidence_inventory(payload, root):
    """Exige bytes locais, SHA-256 real e procedência explícita."""
    if not isinstance(payload, dict) or payload.get("schema_version") != 1:
        raise ValueError("Versão do inventário inválida")
    entries = payload.get("evidence")
    if not isinstance(entries, list):
        raise ValueError("Lista de evidências inválida")
    base = Path(root).resolve()
    seen = set()
    checked = []
    for entry in entries:
        if not isinstance(entry, dict):
            raise ValueError("Evidência inválida")
        eid, rel, digest = (entry.get(k) for k in ("evidence_id", "file", "sha256"))
        if not isinstance(eid, str) or not eid.strip() or eid in seen:
            raise ValueError("ID de evidência inválido ou duplicado")
        if not isinstance(rel, str) or not rel or Path(rel).is_absolute() or "\\" in rel:
            raise ValueError("Caminho de evidência inválido")
        target = (base / rel).resolve()
        if not target.is_relative_to(base) or not target.is_file():
            raise ValueError("Arquivo ausente ou fora do inventário")
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest):
            raise ValueError("SHA-256 inválido")
        source_id = entry.get("source_id")
        if not isinstance(source_id, str) or not source_id.strip():
            raise ValueError("ID da fonte de origem ausente")
        url = entry.get("source_url")
        if not isinstance(url, str):
            raise ValueError("URL de origem inválida")
        parsed = urlparse(url)
        if parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.fragment:
            raise ValueError("URL de origem inválida")
        year = entry.get("year")
        if type(year) is not int or not 1971 <= year <= 2025:
            raise ValueError("Ano fora do recorte")
        if entry.get("edition_id") != f"brasileirao:{year}":
            raise ValueError("Edição inválida")
        retrieved = entry.get("retrieved_at")
        if not isinstance(retrieved, str):
            raise ValueError("Data de coleta ausente")
        try:
            collected_at = datetime.fromisoformat(retrieved.replace("Z", "+00:00"))
        except ValueError as exc:
            raise ValueError("Data de coleta inválida") from exc
        if collected_at.tzinfo is None or collected_at.utcoffset() is None:
            raise ValueError("Data de coleta precisa de fuso horário")
        if entry.get("approved") is not False:
            raise ValueError("Arquivamento não é homologação")
        member = entry.get("archive_member")
        if member is not None:
            if target.suffix != ".zip" or member != f"br{year}.bin":
                raise ValueError("Membro do arquivo deve corresponder à edição")
            if not all(isinstance(entry.get(k), str) and entry[k].strip()
                       for k in ("attribution", "license")):
                raise ValueError("Documento compactado exige atribuição e condições de cópia")
            try:
                with ZipFile(target) as bundle:
                    infos = [info for info in bundle.infolist() if info.filename == member]
                    if len(infos) != 1 or infos[0].is_dir() or not 0 < infos[0].file_size <= 1024 * 1024:
                        raise ValueError("Membro ausente, ambíguo ou acima do limite")
                    with bundle.open(infos[0]) as stream:
                        raw = stream.read(1024 * 1024 + 1)
                    if len(raw) != infos[0].file_size:
                        raise ValueError("Tamanho de membro divergente")
            except (BadZipFile, RuntimeError, OSError) as exc:
                raise ValueError("Arquivo compactado inválido") from exc
        else:
            raw = target.read_bytes()
        actual = hashlib.sha256(raw).hexdigest()
        if actual != digest:
            raise ValueError("SHA-256 divergente: " + eid)
        seen.add(eid)
        checked.append({"evidence_id": eid, "year": year, "sha256": actual, "verified_bytes": True})
    return {"schema_version": 1, "verified_archives": len(checked), "approved_results": 0, "evidence": checked}

def main(argv=None):
    import argparse
    parser = argparse.ArgumentParser(description="Verificar bytes arquivados e hashes")
    parser.add_argument("inventory")
    parser.add_argument("--root", default=".")
    args = parser.parse_args(argv)
    payload = json.loads(Path(args.inventory).read_text(encoding="utf-8"))
    print(json.dumps(validate_evidence_inventory(payload, args.root), ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
