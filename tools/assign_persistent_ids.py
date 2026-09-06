#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Atribui identificadores imutáveis (id, canonicalName, kind, edition) a todas as
entidades dos catálogos legados (Grimório e Raças & Classes), preservando campos
existentes e garantindo contratos estritos para a Ficha de Personagem.
"""

import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def canonical_name(value: str) -> str:
    text = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "", text.lower())


def slugify(text: str) -> str:
    text = unicodedata.normalize("NFKD", str(text or "")).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def update_spells_file(path: Path) -> int:
    if not path.exists():
        return 0
    spells = json.loads(path.read_text(encoding="utf-8"))
    updated = []
    seen_ids = set()
    for s in spells:
        name = s.get("name") or s.get("nome") or ""
        sid = s.get("id") or f"spell-{slugify(name)}"
        if sid in seen_ids:
            raise ValueError(f"ID de magia duplicado em {path}: {sid}")
        seen_ids.add(sid)
        item = dict(s)
        item["id"] = sid
        item["canonicalName"] = canonical_name(name)
        item["kind"] = "magia"
        if "edition" not in item:
            item["edition"] = "2014"
        updated.append(item)
    path.write_text(json.dumps(updated, ensure_ascii=False, indent=2), encoding="utf-8")
    return len(updated)


def update_racas_classes_file(path: Path) -> dict:
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    racas = data.get("racas", [])
    classes = data.get("classes", [])

    for r in racas:
        r_id = r.get("id") or slugify(r.get("nome", ""))
        r["id"] = r_id
        r["canonicalName"] = canonical_name(r.get("nome", ""))
        r["kind"] = "raca"
        if "edition" not in r:
            r["edition"] = "2014"
        for sr in r.get("sub_racas", []):
            sr_id = sr.get("id") or f"{r_id}-{slugify(sr.get('nome', ''))}"
            sr["id"] = sr_id
            sr["canonicalName"] = canonical_name(sr.get("nome", ""))
            sr["kind"] = "sub_raca"
            sr["parentRaceId"] = r_id

    for c in classes:
        c_id = c.get("id") or slugify(c.get("nome", ""))
        c["id"] = c_id
        c["canonicalName"] = canonical_name(c.get("nome", ""))
        c["kind"] = "classe"
        if "edition" not in c:
            c["edition"] = "2014"
        for sc in c.get("sub_classes", []):
            sc_id = sc.get("id") or f"{c_id}-{slugify(sc.get('nome', ''))}"
            sc["id"] = sc_id
            sc["canonicalName"] = canonical_name(sc.get("nome", ""))
            sc["kind"] = "sub_classe"
            sc["parentClassId"] = c_id
        for hab in c.get("habilidades_classe", []):
            hab_id = hab.get("id") or f"{c_id}-{slugify(hab.get('nome', ''))}"
            hab["id"] = hab_id
            hab["canonicalName"] = canonical_name(hab.get("nome", ""))
            hab["kind"] = "habilidade_classe"
            hab["parentClassId"] = c_id

    # O array 'items' é derivado dinamicamente para manter compatibilidade com UI legada
    data["items"] = racas + classes
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"racas": len(racas), "classes": len(classes), "items": len(data["items"])}


def main() -> int:
    spell_paths = [
        ROOT / "Grimorio" / "spells.json",
        ROOT / "Grimorio" / "spells_reviewed.json",
        ROOT / "Grimorio" / "grimoire-dd5e-gh-pages" / "spells.json",
        ROOT / "Grimorio" / "grimoire-dd5e-gh-pages" / "spells_reviewed.json",
    ]
    for p in spell_paths:
        count = update_spells_file(p)
        print(f"Atualizado {p.relative_to(ROOT)}: {count} magias com ID persistente.")

    rc_paths = [
        ROOT / "RacasClasses" / "racas_classes.json",
        ROOT / "RacasClasses" / "racas_classes_reviewed.json",
    ]
    for p in rc_paths:
        res = update_racas_classes_file(p)
        print(f"Atualizado {p.relative_to(ROOT)}: {res}")

    print("Atribuição de IDs persistentes concluída com sucesso!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
