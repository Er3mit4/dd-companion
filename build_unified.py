#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Build script unificado do Projeto D1.

Valida contratos e integridade referencial dos catálogos, carrega módulos
JavaScript estruturados de src/js/ e injeta todos os dados JSON no template
autocontido index.html.
"""

from __future__ import annotations

import json
from pathlib import Path
from tools.validate_build_contracts import validate_contracts

ROOT = Path(__file__).resolve().parent
TEMPLATE = ROOT / "unified_template.html"
OUTPUT = ROOT / "index.html"


def read_json(path: str):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


def load_modular_scripts() -> str:
    js_order = [
        "catalog.js",
        "rules.js",
        "effects.js",
        "storage.js",
        "migration.js",
        "sheet_session.js",
        "sheet_levelup.js",
        "sheet_wizard.js"
    ]
    parts = []
    for filename in js_order:
        file_path = ROOT / "src" / "js" / filename
        if file_path.exists():
            code = file_path.read_text(encoding="utf-8")
            parts.append(f"// --- {filename} ---\n{code}\n")
    return "\n".join(parts)


def main() -> int:
    print("Validando contratos de catálogo e regras...")
    report = validate_contracts()
    if report["status"] != "PASS":
        print("ERRO: Falha na validação de contratos:")
        for err in report["errors"]:
            print(f"  - {err}")
        return 1

    rc_data = read_json("RacasClasses/racas_classes.json")
    # Garante dinamicamente que items contém a coleção consolidada sem duplicações manuais
    rc_data["items"] = rc_data.get("racas", []) + rc_data.get("classes", [])

    payloads = {
        "__SPELLS_DATA__": read_json("Grimorio/spells.json"),
        "__ARSENAL_DATA__": read_json("Arsenal/arsenal.json"),
        "__MONSTERS_DATA__": read_json("Bestiario/monstros.json"),
        "__RACAS_CLASSES_DATA__": rc_data,
        "__CHARACTER_CREATION_DATA__": read_json("Ficha/character_creation_2024.json"),
        "__RULESET_2024_DATA__": read_json("Ficha/ruleset_2024.json"),
    }

    html = TEMPLATE.read_text(encoding="utf-8")

    # Injeta módulos JS
    modular_js = load_modular_scripts()
    if "__MODULAR_SCRIPTS__" in html:
        html = html.replace("__MODULAR_SCRIPTS__", modular_js)

    # Injeta payloads de dados
    for marker, data in payloads.items():
        if marker in html:
            html = html.replace(marker, json.dumps(data, ensure_ascii=False, separators=(",", ":")))

    OUTPUT.write_text(html, encoding="utf-8")

    print(
        f"Gerado {OUTPUT} com {len(payloads['__SPELLS_DATA__'])} magias, "
        f"{len(payloads['__ARSENAL_DATA__'])} itens, {len(payloads['__MONSTERS_DATA__'])} monstros, "
        f"{len(rc_data.get('racas', []))} raças, {len(rc_data.get('classes', []))} classes legadas "
        f"e regras completas de D&D 2024 (CharacterV2)."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
