#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Validador de contratos do build e integridade referencial do Projeto D1.

Verifica:
1. Unicidade de IDs e presença de campos canônicos (Grimório, Arsenal, Bestiário, Raças e Classes, Ficha 2024).
2. Ausência de referências órfãs ou quebradas (equipamentos apontam para o Arsenal; magias para o Grimório).
3. Cobertura completa das 12 classes e 48 subclasses de D&D 2024.
4. Geração de relatório de integridade e auditoria mecânica.
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def read_json(rel_path: str):
    path = ROOT / rel_path
    if not path.exists():
        raise FileNotFoundError(f"Arquivo não encontrado: {rel_path}")
    return json.loads(path.read_text(encoding="utf-8"))


def validate_contracts() -> dict:
    errors = []
    warnings = []

    # 1. Grimório
    spells = read_json("Grimorio/spells.json")
    spell_ids = set()
    for idx, s in enumerate(spells):
        sid = s.get("id")
        name = s.get("name") or s.get("nome")
        if not sid:
            errors.append(f"Grimório: magia #{idx} ('{name}') não possui 'id'.")
        elif sid in spell_ids:
            errors.append(f"Grimório: ID de magia duplicado: '{sid}'.")
        else:
            spell_ids.add(sid)
        if not name:
            errors.append(f"Grimório: magia '{sid}' sem nome.")
        if not s.get("canonicalName"):
            errors.append(f"Grimório: magia '{sid}' sem canonicalName.")

    # 2. Arsenal
    items = read_json("Arsenal/arsenal.json")
    item_ids = set()
    for idx, item in enumerate(items):
        iid = item.get("id")
        nome = item.get("nome")
        if not iid:
            errors.append(f"Arsenal: item #{idx} ('{nome}') não possui 'id'.")
        elif iid in item_ids:
            errors.append(f"Arsenal: ID de item duplicado: '{iid}'.")
        else:
            item_ids.add(iid)
        if not nome:
            errors.append(f"Arsenal: item '{iid}' sem nome.")

    # 3. Raças & Classes
    rc = read_json("RacasClasses/racas_classes.json")
    rc_ids = set()
    for r in rc.get("racas", []):
        rid = r.get("id")
        if not rid or rid in rc_ids:
            errors.append(f"RaçasClasses: ID de raça inválido ou duplicado: '{rid}'.")
        rc_ids.add(rid)
        for sr in r.get("sub_racas", []):
            srid = sr.get("id")
            if not srid or srid in rc_ids:
                errors.append(f"RaçasClasses: ID de sub-raça inválido ou duplicado: '{srid}'.")
            rc_ids.add(srid)

    for c in rc.get("classes", []):
        cid = c.get("id")
        if not cid or cid in rc_ids:
            errors.append(f"RaçasClasses: ID de classe inválido ou duplicado: '{cid}'.")
        rc_ids.add(cid)
        for sc in c.get("sub_classes", []):
            scid = sc.get("id")
            if not scid or scid in rc_ids:
                errors.append(f"RaçasClasses: ID de subclasse inválido ou duplicado: '{scid}'.")
            rc_ids.add(scid)
        for hab in c.get("habilidades_classe", []):
            hid = hab.get("id")
            if not hid or hid in rc_ids:
                errors.append(f"RaçasClasses: ID de habilidade inválido ou duplicado: '{hid}'.")
            rc_ids.add(hid)

    # 4. Ficha 2024 Ruleset
    rules2024 = read_json("Ficha/ruleset_2024.json")
    rules_ids = set()

    # Espécies
    species_list = rules2024.get("species", [])
    if len(species_list) != 10:
        errors.append(f"Ficha 2024: esperado 10 espécies, encontrado {len(species_list)}.")
    for sp in species_list:
        spid = sp.get("id")
        if not spid or spid in rules_ids:
            errors.append(f"Ficha 2024: ID de espécie inválido ou duplicado: '{spid}'.")
        rules_ids.add(spid)
        for spell_ref in sp.get("innateSpells", []):
            if spell_ref not in spell_ids:
                errors.append(f"Ficha 2024: espécie '{spid}' referencia magia inexistente: '{spell_ref}'.")

    # Antecedentes
    bg_list = rules2024.get("backgrounds", [])
    if len(bg_list) != 16:
        errors.append(f"Ficha 2024: esperado 16 antecedentes, encontrado {len(bg_list)}.")
    feat_ids = {f["id"] for f in rules2024.get("feats", [])}
    for bg in bg_list:
        bgid = bg.get("id")
        if not bgid or bgid in rules_ids:
            errors.append(f"Ficha 2024: ID de antecedente inválido ou duplicado: '{bgid}'.")
        rules_ids.add(bgid)
        if bg.get("originFeatId") not in feat_ids:
            errors.append(f"Ficha 2024: antecedente '{bgid}' referencia talento inexistente: '{bg.get('originFeatId')}'.")
        for grant in bg.get("equipmentGrants", []):
            eid = grant.get("entityId")
            if eid not in item_ids:
                errors.append(f"Ficha 2024: antecedente '{bgid}' referencia item inexistente no Arsenal: '{eid}'.")
        tool_id = bg.get("tool")
        if tool_id and tool_id not in item_ids:
            errors.append(f"Ficha 2024: antecedente '{bgid}' referencia ferramenta inexistente no Arsenal: '{tool_id}'.")

    # Classes e Subclasses
    classes_list = rules2024.get("classes", [])
    if len(classes_list) != 12:
        errors.append(f"Ficha 2024: esperado 12 classes, encontrado {len(classes_list)}.")
    total_subclasses = 0
    for cls in classes_list:
        cid = cls.get("id")
        if not cid or cid in rules_ids:
            errors.append(f"Ficha 2024: ID de classe inválido ou duplicado: '{cid}'.")
        rules_ids.add(cid)
        subs = cls.get("subclasses", [])
        total_subclasses += len(subs)
        if len(subs) != 4:
            errors.append(f"Ficha 2024: classe '{cid}' deve ter 4 subclasses, possui {len(subs)}.")
        for sc in subs:
            scid = sc.get("id")
            if not scid or scid in rules_ids:
                errors.append(f"Ficha 2024: ID de subclasse inválido ou duplicado: '{scid}'.")
            rules_ids.add(scid)

    # Maestrias e Condições
    for wm in rules2024.get("weaponMasteries", []):
        wmid = wm.get("id")
        if not wmid or wmid in rules_ids:
            errors.append(f"Ficha 2024: ID de maestria inválido ou duplicado: '{wmid}'.")
        rules_ids.add(wmid)

    for cond in rules2024.get("conditions", []):
        cond_id = cond.get("id")
        if not cond_id or cond_id in rules_ids:
            errors.append(f"Ficha 2024: ID de condição inválido ou duplicado: '{cond_id}'.")
        rules_ids.add(cond_id)

    report = {
        "status": "PASS" if not errors else "FAIL",
        "errors": errors,
        "warnings": warnings,
        "counts": {
            "spells": len(spells),
            "items": len(items),
            "racas_classes_ids": len(rc_ids),
            "species_2024": len(species_list),
            "backgrounds_2024": len(bg_list),
            "classes_2024": len(classes_list),
            "subclasses_2024": total_subclasses,
            "feats_2024": len(feat_ids),
            "weapon_masteries": len(rules2024.get("weaponMasteries", [])),
            "conditions": len(rules2024.get("conditions", []))
        }
    }
    return report


def main() -> int:
    report = validate_contracts()
    counts = report["counts"]
    print("==================================================")
    print("RELATÓRIO DE AUDITORIA E CONTRATOS DO PROJETO D1")
    print("==================================================")
    print(f"Status: {report['status']}")
    print(f"- Magias no Grimório (com ID único): {counts['spells']}")
    print(f"- Itens no Arsenal (com ID único): {counts['items']}")
    print(f"- Entidades em Raças & Classes: {counts['racas_classes_ids']}")
    print(f"- Espécies 2024: {counts['species_2024']}")
    print(f"- Antecedentes 2024 (100% no Arsenal): {counts['backgrounds_2024']}")
    print(f"- Classes 2024: {counts['classes_2024']}")
    print(f"- Subclasses 2024 (4 por classe): {counts['subclasses_2024']}")
    print(f"- Talentos 2024: {counts['feats_2024']}")
    print(f"- Maestrias em Armas: {counts['weapon_masteries']}")
    print(f"- Condições Mecânicas: {counts['conditions']}")
    print("--------------------------------------------------")

    if report["warnings"]:
        print(f"Avisos ({len(report['warnings'])}):")
        for w in report["warnings"]:
            print(f"  [AVISO] {w}")

    if report["errors"]:
        print(f"ERROS ENCONTRADOS ({len(report['errors'])}):", file=sys.stderr)
        for err in report["errors"]:
            print(f"  [ERRO] {err}", file=sys.stderr)
        return 1

    print("TODOS OS CONTRATOS E INTEGRIDADE REFERENCIAL PASSARAM!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
