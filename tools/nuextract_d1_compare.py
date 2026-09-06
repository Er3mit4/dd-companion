#!/usr/bin/env python3
from __future__ import annotations

import argparse
import base64
import json
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import fitz
import requests


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from extraction_sources import pdf_path  # noqa: E402


API_BASE = "http://localhost:9000/v1"
MODEL = "nuextract3"
OUTPUT_DIR = ROOT / "docs" / "nuextract_eval"
SPELL_LEAK_PATTERNS = (": 1 ação", ": 1 minuto", ": 1 ação bônus", ": 1 hora")


SPELL_TEMPLATE = {
    "magias": [
        {
            "name": "verbatim-string",
            "school": "verbatim-string",
            "level": "verbatim-string",
            "cast_time": "verbatim-string",
            "range": "verbatim-string",
            "components": "verbatim-string",
            "duration": "verbatim-string",
            "classes": "verbatim-string",
            "description": "verbatim-string",
            "page_print": "integer",
            "page_pdf": "integer",
        }
    ]
}


ITEM_TEMPLATE = {
    "itens": [
        {
            "nome": "verbatim-string",
            "categoria": "verbatim-string",
            "tipo": "verbatim-string",
            "raridade": "verbatim-string",
            "sintonizacao": "boolean",
            "descricao": "verbatim-string",
            "tabelas": [
                {
                    "headers": ["verbatim-string"],
                    "rows": [["verbatim-string"]],
                }
            ],
            "pagina_livro": "integer",
            "pagina_pdf": "integer",
            "referencia": "verbatim-string",
        }
    ]
}


MONSTER_TEMPLATE = {
    "monstros": [
        {
            "nome": "verbatim-string",
            "tipo_linha": "verbatim-string",
            "tamanho": "verbatim-string",
            "tipo_criatura": "verbatim-string",
            "alinhamento": "verbatim-string",
            "ca": "verbatim-string",
            "pv": "verbatim-string",
            "pv_dados": "verbatim-string",
            "deslocamento": "verbatim-string",
            "habilidades": {
                "FOR": {"valor": "integer", "mod": "verbatim-string"},
                "DES": {"valor": "integer", "mod": "verbatim-string"},
                "CON": {"valor": "integer", "mod": "verbatim-string"},
                "INT": {"valor": "integer", "mod": "verbatim-string"},
                "SAB": {"valor": "integer", "mod": "verbatim-string"},
                "CAR": {"valor": "integer", "mod": "verbatim-string"},
            },
            "pericias": "verbatim-string",
            "sentidos": "verbatim-string",
            "idiomas": "verbatim-string",
            "nd": "verbatim-string",
            "xp": "verbatim-string",
            "descricao": "verbatim-string",
            "habilidades_especiais": [{"nome": "verbatim-string", "descricao": "verbatim-string"}],
            "acoes": [{"nome": "verbatim-string", "descricao": "verbatim-string"}],
            "pagina_livro": "integer",
            "pagina_pdf": "integer",
        }
    ]
}


RACE_CLASS_TEMPLATE = {
    "racas": [
        {
            "nome": "verbatim-string",
            "descricao_lore": "verbatim-string",
            "aumento_atributos": "verbatim-string",
            "tamanho": "verbatim-string",
            "deslocamento": "verbatim-string",
            "habilidades_raciais": [{"nome": "verbatim-string", "descricao": "verbatim-string"}],
            "sub_racas": [
                {
                    "nome": "verbatim-string",
                    "aumento_atributos": "verbatim-string",
                    "habilidades": [{"nome": "verbatim-string", "descricao": "verbatim-string"}],
                }
            ],
            "pagina_livro": "integer",
            "pagina_pdf": "integer",
        }
    ],
    "classes": [
        {
            "nome": "verbatim-string",
            "dado_de_vida": "verbatim-string",
            "proficiencias_armadura": "verbatim-string",
            "proficiencias_armas": "verbatim-string",
            "testes_resistencia": "verbatim-string",
            "habilidades_classe": [{"nome": "verbatim-string", "descricao": "verbatim-string"}],
            "pagina_livro": "integer",
            "pagina_pdf": "integer",
        }
    ],
}


@dataclass(frozen=True)
class Case:
    key: str
    book: str
    page_pdf: int
    template: dict[str, Any]
    instructions: str
    image_scale: float
    output_key: str
    current_json: Path
    include_page_text: bool = True


CASES = {
    "spells-page-275": Case(
        key="spells-page-275",
        book="phb",
        page_pdf=275,
        template=SPELL_TEMPLATE,
        instructions=(
            "Extraia somente magias completas visíveis nesta página. Preserve texto em português "
            "exatamente como aparece quando possível. page_pdf deve ser 275. Responda somente JSON válido."
        ),
        image_scale=1.5,
        output_key="magias",
        current_json=ROOT / "Grimorio" / "spells.json",
    ),
    "spells-page-287": Case(
        key="spells-page-287",
        book="phb",
        page_pdf=287,
        template=SPELL_TEMPLATE,
        instructions=(
            "Extraia somente magias completas visíveis nesta página. Preserve texto em português "
            "exatamente como aparece quando possível. page_pdf deve ser 287. Responda somente JSON válido."
        ),
        image_scale=1.5,
        output_key="magias",
        current_json=ROOT / "Grimorio" / "spells.json",
    ),
    "arsenal-page-204": Case(
        key="arsenal-page-204",
        book="dmg",
        page_pdf=204,
        template=ITEM_TEMPLATE,
        instructions=(
            "Extraia somente itens mágicos completos visíveis nesta página. Preserve tabelas como "
            "headers e rows. page_pdf deve ser 204. Responda somente JSON válido."
        ),
        image_scale=1.75,
        output_key="itens",
        current_json=ROOT / "Arsenal" / "arsenal.json",
        include_page_text=False,
    ),
    "monster-page-13": Case(
        key="monster-page-13",
        book="mm",
        page_pdf=13,
        template=MONSTER_TEMPLATE,
        instructions=(
            "Extraia somente monstros completos visíveis nesta página. Use a imagem para layout e "
            "o texto fornecido para fidelidade. Não resuma ações; inclua a descrição completa. "
            "page_pdf deve ser 13. Responda somente JSON válido."
        ),
        image_scale=1.75,
        output_key="monstros",
        current_json=ROOT / "Bestiario" / "monstros.json",
    ),
    "racas-page-39": Case(
        key="racas-page-39",
        book="phb",
        page_pdf=39,
        template=RACE_CLASS_TEMPLATE,
        instructions=(
            "Extraia somente raças, sub-raças, habilidades raciais e dados mecânicos completos "
            "visíveis nesta página. Use a imagem para layout e o texto fornecido para fidelidade. "
            "page_pdf deve ser 39. Responda somente JSON válido."
        ),
        image_scale=1.75,
        output_key="racas",
        current_json=ROOT / "RacasClasses" / "racas_classes.json",
    ),
}


def normalize_name(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value or "")
    ascii_only = "".join(char for char in normalized if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", ascii_only.casefold()).strip()


def build_structured_prompt(
    template: dict[str, Any],
    instructions: str,
    page_text: str = "",
) -> str:
    document = "<|vision_start|><|image_pad|><|vision_end|>"
    if page_text:
        document += "\n" + page_text.strip()
    return (
        "【task】structured\n"
        f"【template_start】{json.dumps(template, ensure_ascii=False)}【template_end】\n"
        f"【instructions_start】{instructions}【instructions_end】\n"
        f"【document_start】\n{document}\n【document_end】"
    )


def parse_model_json(content: str) -> Any:
    text = content.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        text = "\n".join(lines).strip()
    return json.loads(text)


def render_page(case: Case, output_dir: Path) -> tuple[Path, str]:
    pdf = fitz.open(pdf_path(case.book))
    page = pdf[case.page_pdf - 1]
    pix = page.get_pixmap(matrix=fitz.Matrix(case.image_scale, case.image_scale), alpha=False)
    image_path = output_dir / f"{case.key}.png"
    pix.save(image_path)
    return image_path, page.get_text("text")


def call_nuextract(
    case: Case,
    image_path: Path,
    page_text: str,
    api_base: str,
    model: str,
    timeout: int,
) -> str:
    prompt = build_structured_prompt(
        case.template,
        case.instructions,
        page_text=page_text if case.include_page_text else "",
    )
    img_b64 = base64.b64encode(image_path.read_bytes()).decode("ascii")
    response = requests.post(
        f"{api_base.rstrip('/')}/chat/completions",
        json={
            "model": model,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": prompt},
                        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{img_b64}"}},
                    ],
                }
            ],
            "temperature": 0.1,
            "max_tokens": 8192,
        },
        timeout=timeout,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]


def index_current(records: list[dict[str, Any]], name_field: str) -> dict[str, dict[str, Any]]:
    return {normalize_name(str(record.get(name_field, ""))): record for record in records}


def description_ratio(candidate: str, current: str) -> float:
    return len(candidate or "") / max(len(current or ""), 1)


def table_blocks_from_extracted(tables: list[dict[str, Any]] | None) -> list[dict[str, Any]]:
    return [
        {"type": "table", "headers": table.get("headers") or [], "rows": table.get("rows") or []}
        for table in tables or []
        if table.get("headers") and table.get("rows")
    ]


def evaluate_spell_candidate(current: dict[str, Any], extracted: dict[str, Any]) -> dict[str, Any]:
    name = extracted.get("name") or current.get("name")
    reasons: list[str] = []
    guards = ["preserve_existing_schema"]
    proposed_changes: dict[str, Any] = {}

    if normalize_name(current.get("name", "")) != normalize_name(extracted.get("name", "")):
        reasons.append("name_mismatch")

    current_description = current.get("description") or ""
    extracted_description = extracted.get("description") or ""
    ratio = description_ratio(extracted_description, current_description)
    if ratio < 0.75:
        reasons.append("description_too_short")

    ocr_errors = [needle for needle in ("Destrêsse", "rodasas") if needle in extracted_description]
    if ocr_errors:
        reasons.append("suspected_ocr_error")

    if current.get("classes") and not extracted.get("classes"):
        guards.append("preserve_existing_classes")

    current_has_action_leak = any(pattern in current_description for pattern in SPELL_LEAK_PATTERNS)
    extracted_has_action_leak = any(pattern in extracted_description for pattern in SPELL_LEAK_PATTERNS)
    if current_has_action_leak and not extracted_has_action_leak and not reasons:
        proposed_changes["description"] = extracted_description

    if reasons:
        return {
            "name": name,
            "status": "rejected",
            "reasons": reasons,
            "guards": guards,
            "metrics": {"description_ratio": round(ratio, 3)},
        }
    if not proposed_changes:
        return {
            "name": name,
            "status": "no_candidate",
            "reasons": ["no_safe_change_detected"],
            "guards": guards,
            "metrics": {"description_ratio": round(ratio, 3)},
        }
    return {
        "name": name,
        "status": "accepted_candidate",
        "reasons": [],
        "guards": guards,
        "metrics": {"description_ratio": round(ratio, 3)},
        "proposed_changes": proposed_changes,
    }


def evaluate_item_candidate(current: dict[str, Any], extracted: dict[str, Any]) -> dict[str, Any]:
    name = extracted.get("nome") or current.get("nome")
    reasons: list[str] = []
    guards = ["preserve_existing_schema", "preserve_existing_category_type", "preserve_existing_pagination"]

    if normalize_name(current.get("nome", "")) != normalize_name(extracted.get("nome", "")):
        reasons.append("name_mismatch")

    if extracted.get("pagina_pdf") and extracted.get("pagina_pdf") != current.get("pagina_pdf"):
        reasons.append("page_pdf_mismatch")

    extracted_description = extracted.get("descricao") or ""
    current_description = current.get("descricao") or ""
    if extracted_description and extracted_description not in current_description:
        guards.append("do_not_replace_description_without_manual_review")

    proposed_changes: dict[str, Any] = {}
    table_blocks = table_blocks_from_extracted(extracted.get("tabelas"))
    if table_blocks:
        proposed_changes["descricao_blocos"] = table_blocks

    preserved_fields = {
        key: current.get(key)
        for key in ("id", "categoria", "tipo", "fonte", "pagina_livro", "pagina_pdf", "referencia")
        if key in current
    }

    if reasons:
        return {
            "name": name,
            "status": "rejected",
            "reasons": reasons,
            "guards": guards,
            "preserved_fields": preserved_fields,
        }
    if not proposed_changes:
        return {
            "name": name,
            "status": "no_candidate",
            "reasons": ["no_structured_table_or_safe_change"],
            "guards": guards,
            "preserved_fields": preserved_fields,
        }
    return {
        "name": name,
        "status": "accepted_candidate",
        "reasons": [],
        "guards": guards,
        "preserved_fields": preserved_fields,
        "proposed_changes": proposed_changes,
    }


def evaluate_monster_candidate(current: dict[str, Any], extracted: dict[str, Any]) -> dict[str, Any]:
    name = extracted.get("nome") or current.get("nome")
    reasons: list[str] = []
    guards = ["preserve_existing_schema", "preserve_existing_lore_unless_complete"]

    if normalize_name(current.get("nome", "")) != normalize_name(extracted.get("nome", "")):
        reasons.append("name_mismatch")

    current_description = current.get("descricao") or ""
    extracted_description = extracted.get("descricao") or ""
    ratio = description_ratio(extracted_description, current_description)
    if ratio < 0.85:
        reasons.append("description_too_short")

    current_languages = {part.strip() for part in (current.get("idiomas") or "").split(",") if part.strip()}
    extracted_languages = {part.strip() for part in (extracted.get("idiomas") or "").split(",") if part.strip()}
    if current_languages and not current_languages.issubset(extracted_languages):
        reasons.append("lost_existing_idioma")

    extracted_actions = extracted.get("acoes") or []
    current_actions = current.get("acoes") or []
    if len(extracted_actions) < len(current_actions):
        reasons.append("lost_actions")
    if extracted_actions and not all(action.get("descricao") for action in extracted_actions if isinstance(action, dict)):
        reasons.append("action_description_missing")

    proposed_changes: dict[str, Any] = {}
    if not reasons and extracted_actions:
        proposed_changes["acoes"] = [
            f"{action.get('nome')}. {action.get('descricao')}".strip()
            for action in extracted_actions
            if isinstance(action, dict) and action.get("nome") and action.get("descricao")
        ]

    if reasons:
        return {
            "name": name,
            "status": "rejected",
            "reasons": reasons,
            "guards": guards,
            "metrics": {"description_ratio": round(ratio, 3)},
        }
    if not proposed_changes:
        return {
            "name": name,
            "status": "no_candidate",
            "reasons": ["no_safe_change_detected"],
            "guards": guards,
            "metrics": {"description_ratio": round(ratio, 3)},
        }
    return {
        "name": name,
        "status": "accepted_candidate",
        "reasons": [],
        "guards": guards,
        "metrics": {"description_ratio": round(ratio, 3)},
        "proposed_changes": proposed_changes,
    }


def compare_spells(extracted: dict[str, Any], current: list[dict[str, Any]]) -> dict[str, Any]:
    by_name = index_current(current, "name")
    rows = []
    for spell in extracted.get("magias", []):
        name = spell.get("name", "")
        current_spell = by_name.get(normalize_name(name))
        if not current_spell:
            rows.append({"name": name, "status": "missing-current"})
            continue
        current_description = current_spell.get("description") or ""
        extracted_description = spell.get("description") or ""
        rows.append(
            {
                "name": name,
                "current_has_action_leak": any(pattern in current_description for pattern in SPELL_LEAK_PATTERNS),
                "nuextract_has_action_leak": any(pattern in extracted_description for pattern in SPELL_LEAK_PATTERNS),
                "current_length": len(current_description),
                "nuextract_length": len(extracted_description),
                "length_ratio": round(len(extracted_description) / max(len(current_description), 1), 3),
                "classes_missing_in_nuextract": not bool(spell.get("classes")),
                "notable_nuextract_ocr_errors": [
                    needle for needle in ("Destrêsse", "rodasas", "simular") if needle in extracted_description
                ],
            }
        )
    return {"records": rows}


def compare_items(extracted: dict[str, Any], current: list[dict[str, Any]]) -> dict[str, Any]:
    by_name = index_current(current, "nome")
    rows = []
    for item in extracted.get("itens", []):
        name = item.get("nome", "")
        current_item = by_name.get(normalize_name(name))
        if not current_item:
            rows.append({"name": name, "status": "missing-current"})
            continue
        current_tables = [
            {"headers": block.get("headers"), "rows": block.get("rows")}
            for block in current_item.get("descricao_blocos", [])
            if block.get("type") == "table"
        ]
        rows.append(
            {
                "name": name,
                "current_categoria": current_item.get("categoria"),
                "nuextract_categoria": item.get("categoria"),
                "current_tipo": current_item.get("tipo"),
                "nuextract_tipo": item.get("tipo"),
                "current_pagina_livro": current_item.get("pagina_livro"),
                "nuextract_pagina_livro": item.get("pagina_livro"),
                "tables_match_current": item.get("tabelas") == current_tables,
                "description_contained_in_current": (item.get("descricao") or "") in (current_item.get("descricao") or ""),
            }
        )
    return {"records": rows}


def compare_monsters(extracted: dict[str, Any], current: list[dict[str, Any]]) -> dict[str, Any]:
    by_name = index_current(current, "nome")
    rows = []
    for monster in extracted.get("monstros", []):
        name = monster.get("nome", "")
        current_monster = by_name.get(normalize_name(name))
        if not current_monster:
            rows.append({"name": name, "status": "missing-current"})
            continue
        current_description = current_monster.get("descricao") or ""
        extracted_description = monster.get("descricao") or ""
        rows.append(
            {
                "name": name,
                "ca_match": monster.get("ca") == current_monster.get("ca"),
                "habilidades_match": monster.get("habilidades") == current_monster.get("habilidades"),
                "current_idiomas": current_monster.get("idiomas"),
                "nuextract_idiomas": monster.get("idiomas"),
                "current_actions_count": len(current_monster.get("acoes") or []),
                "nuextract_actions_count": len(monster.get("acoes") or []),
                "actions_have_descriptions": all(action.get("descricao") for action in monster.get("acoes") or []),
                "current_length": len(current_description),
                "nuextract_length": len(extracted_description),
                "length_ratio": round(len(extracted_description) / max(len(current_description), 1), 3),
            }
        )
    return {"records": rows}


def compare_races_classes(extracted: dict[str, Any], current: dict[str, Any]) -> dict[str, Any]:
    races = current.get("racas") or []
    by_name = index_current(races, "nome")
    rows = []
    for race in extracted.get("racas", []):
        name = race.get("nome", "")
        current_race = by_name.get(normalize_name(name))
        if not current_race:
            rows.append({"name": name, "status": "missing-current"})
            continue
        current_traits = current_race.get("habilidades_raciais") or []
        extracted_traits = race.get("habilidades_raciais") or []
        rows.append(
            {
                "name": name,
                "current_traits_count": len(current_traits),
                "nuextract_traits_count": len(extracted_traits),
                "current_subraces_count": len(current_race.get("sub_racas") or []),
                "nuextract_subraces_count": len(race.get("sub_racas") or []),
                "current_lore_length": len(current_race.get("descricao_lore") or ""),
                "nuextract_lore_length": len(race.get("descricao_lore") or ""),
            }
        )
    return {"records": rows}


def compare_case(case: Case, parsed: dict[str, Any]) -> dict[str, Any]:
    current = json.loads(case.current_json.read_text(encoding="utf-8"))
    if case.key.startswith("spells"):
        return compare_spells(parsed, current)
    if case.key.startswith("arsenal"):
        return compare_items(parsed, current)
    if case.key.startswith("monster"):
        return compare_monsters(parsed, current)
    if case.key.startswith("racas"):
        return compare_races_classes(parsed, current)
    raise ValueError(f"Comparador ausente para {case.key}")


def review_candidates_for_case(case: Case, parsed: dict[str, Any]) -> list[dict[str, Any]]:
    current = json.loads(case.current_json.read_text(encoding="utf-8"))
    if case.key.startswith("spells"):
        by_name = index_current(current, "name")
        candidates = []
        for spell in parsed.get("magias", []):
            current_spell = by_name.get(normalize_name(spell.get("name", "")))
            if current_spell:
                candidates.append(evaluate_spell_candidate(current_spell, spell))
            else:
                candidates.append({"name": spell.get("name"), "status": "rejected", "reasons": ["missing-current"]})
        return candidates
    if case.key.startswith("arsenal"):
        by_name = index_current(current, "nome")
        candidates = []
        for item in parsed.get("itens", []):
            current_item = by_name.get(normalize_name(item.get("nome", "")))
            if current_item:
                candidates.append(evaluate_item_candidate(current_item, item))
            else:
                candidates.append({"name": item.get("nome"), "status": "rejected", "reasons": ["missing-current"]})
        return candidates
    if case.key.startswith("monster"):
        by_name = index_current(current, "nome")
        candidates = []
        for monster in parsed.get("monstros", []):
            current_monster = by_name.get(normalize_name(monster.get("nome", "")))
            if current_monster:
                candidates.append(evaluate_monster_candidate(current_monster, monster))
            else:
                candidates.append({"name": monster.get("nome"), "status": "rejected", "reasons": ["missing-current"]})
        return candidates
    if case.key.startswith("racas"):
        candidates = []
        for race in parsed.get("racas", []):
            candidates.append(
                {
                    "name": race.get("nome"),
                    "status": "rejected",
                    "reasons": ["racas_classes_apply_guard_not_implemented"],
                    "guards": ["manual_review_required"],
                }
            )
        return candidates
    raise ValueError(f"Revisor ausente para {case.key}")


def record_name(record: dict[str, Any], module: str) -> str:
    return str(record.get("name" if module == "spell" else "nome", ""))


def replace_or_append_table_blocks(
    current_blocks: list[dict[str, Any]],
    candidate_blocks: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], bool]:
    blocks = [dict(block) for block in current_blocks]
    changed = False
    for candidate in candidate_blocks:
        if candidate.get("type") != "table":
            continue
        candidate_headers = candidate.get("headers") or []
        table_indexes = [index for index, block in enumerate(blocks) if block.get("type") == "table"]
        replaced = False
        for index, block in enumerate(blocks):
            if block.get("type") == "table" and block.get("headers") == candidate_headers:
                if block != candidate:
                    blocks[index] = candidate
                    changed = True
                replaced = True
                break
        if not replaced and len(table_indexes) == 1 and len(candidate_blocks) == 1:
            index = table_indexes[0]
            if blocks[index] != candidate:
                blocks[index] = candidate
                changed = True
            replaced = True
        if not replaced:
            blocks.append(candidate)
            changed = True
    return blocks, changed


def apply_candidate_to_record(record: dict[str, Any], candidate: dict[str, Any], module: str) -> bool:
    if candidate.get("status") != "accepted_candidate":
        return False
    if normalize_name(record_name(record, module)) != normalize_name(str(candidate.get("name", ""))):
        return False

    changes = candidate.get("proposed_changes") or {}
    changed = False
    if module == "spell" and "description" in changes:
        if record.get("description") != changes["description"]:
            record["description"] = changes["description"]
            changed = True
    elif module == "item" and "descricao_blocos" in changes:
        merged, merged_changed = replace_or_append_table_blocks(
            record.get("descricao_blocos") or [],
            changes.get("descricao_blocos") or [],
        )
        if merged_changed:
            record["descricao_blocos"] = merged
            changed = True
    elif module == "monster" and "acoes" in changes:
        if record.get("acoes") != changes["acoes"]:
            record["acoes"] = changes["acoes"]
            changed = True
    return changed


def apply_candidates_to_records(
    records: list[dict[str, Any]],
    candidates: list[dict[str, Any]],
    module: str,
) -> list[str]:
    by_name = {normalize_name(record_name(record, module)): record for record in records}
    changed_names: list[str] = []
    for candidate in candidates:
        record = by_name.get(normalize_name(str(candidate.get("name", ""))))
        if record and apply_candidate_to_record(record, candidate, module):
            changed_names.append(str(candidate.get("name")))
    return changed_names


def apply_summary(summary_path: Path, target_paths: list[Path]) -> dict[str, Any]:
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    case_key = summary.get("case", "")
    if case_key.startswith("spells"):
        module = "spell"
    elif case_key.startswith("arsenal"):
        module = "item"
    elif case_key.startswith("monster"):
        module = "monster"
    else:
        raise ValueError(f"Tipo de summary desconhecido: {case_key}")

    candidates = summary.get("review_candidates") or []
    result = {"summary": str(summary_path), "targets": []}
    for target_path in target_paths:
        records = json.loads(target_path.read_text(encoding="utf-8"))
        if not isinstance(records, list):
            raise ValueError(f"Destino precisa ser lista JSON: {target_path}")
        changed_names = apply_candidates_to_records(records, candidates, module)
        if changed_names:
            target_path.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        result["targets"].append({"path": str(target_path), "changed": changed_names})
    return result


def run_case(case: Case, args: argparse.Namespace) -> dict[str, Any]:
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)
    image_path, page_text = render_page(case, output_dir)
    raw_content = call_nuextract(case, image_path, page_text, args.api, args.model, args.timeout)
    raw_path = output_dir / f"{case.key}.nuextract.txt"
    raw_path.write_text(raw_content, encoding="utf-8")
    parsed = parse_model_json(raw_content)
    parsed_path = output_dir / f"{case.key}.nuextract.json"
    parsed_path.write_text(json.dumps(parsed, ensure_ascii=False, indent=2), encoding="utf-8")
    comparison = compare_case(case, parsed)
    review_candidates = review_candidates_for_case(case, parsed)
    summary = {
        "case": case.key,
        "book": case.book,
        "page_pdf": case.page_pdf,
        "image": str(image_path.relative_to(ROOT)),
        "raw": str(raw_path.relative_to(ROOT)),
        "parsed": str(parsed_path.relative_to(ROOT)),
        "comparison": comparison,
        "review_candidates": review_candidates,
    }
    summary_path = output_dir / f"{case.key}.summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Compare NuExtract3 output against current Projeto D1 JSON.")
    parser.add_argument("--case", choices=[*CASES.keys(), "all"], default="all")
    parser.add_argument("--api", default=API_BASE)
    parser.add_argument("--model", default=MODEL)
    parser.add_argument("--output", default=str(OUTPUT_DIR))
    parser.add_argument("--timeout", type=int, default=600)
    parser.add_argument("--apply-summary", action="append", default=[])
    parser.add_argument("--target", action="append", default=[])
    args = parser.parse_args()

    if args.apply_summary:
        if not args.target:
            raise SystemExit("--target e obrigatorio com --apply-summary")
        results = [
            apply_summary(Path(summary), [Path(target) for target in args.target])
            for summary in args.apply_summary
        ]
        print(json.dumps(results, ensure_ascii=False, indent=2))
        return 0

    selected = CASES.values() if args.case == "all" else [CASES[args.case]]
    summaries = [run_case(case, args) for case in selected]
    print(json.dumps(summaries, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
