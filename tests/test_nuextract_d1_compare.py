import importlib.util
import json
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "nuextract_d1_compare.py"


def load_module():
    spec = importlib.util.spec_from_file_location("nuextract_d1_compare", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class NuExtractD1CompareTests(unittest.TestCase):
    def test_structured_prompt_includes_template_and_document_text(self):
        mod = load_module()

        prompt = mod.build_structured_prompt(
            {"nome": "verbatim-string"},
            "Use o schema do D1.",
            page_text="Texto extraido pelo PyMuPDF.",
        )

        self.assertIn("【task】structured", prompt)
        self.assertIn("【template_start】", prompt)
        self.assertIn(json.dumps({"nome": "verbatim-string"}, ensure_ascii=False), prompt)
        self.assertIn("<|vision_start|><|image_pad|><|vision_end|>", prompt)
        self.assertIn("Texto extraido pelo PyMuPDF.", prompt)
        self.assertTrue(prompt.endswith("【document_end】"))

    def test_parse_model_json_strips_markdown_fences(self):
        mod = load_module()

        parsed = mod.parse_model_json("```json\n{\"ok\": true}\n```")

        self.assertEqual(parsed, {"ok": True})

    def test_normalize_name_ignores_case_and_accents(self):
        mod = load_module()

        self.assertEqual(mod.normalize_name("Poção de Resistência"), "pocao de resistencia")

    def test_spell_candidate_only_proposes_description_when_complete(self):
        mod = load_module()
        current = {
            "name": "VIAGEM PLANAR",
            "classes": "Bruxo, Clérigo",
            "description": "Texto correto. : 1 ação Continuação longa.",
        }
        extracted = {
            "name": "VIAGEM PLANAR",
            "classes": None,
            "description": "Texto correto. Continuação longa.",
        }

        candidate = mod.evaluate_spell_candidate(current, extracted)

        self.assertEqual(candidate["status"], "accepted_candidate")
        self.assertEqual(candidate["proposed_changes"], {"description": extracted["description"]})
        self.assertIn("preserve_existing_classes", candidate["guards"])

    def test_spell_candidate_rejects_short_replacement(self):
        mod = load_module()
        current = {"name": "VÍNCULO PROTETOR", "description": "A" * 1000}
        extracted = {"name": "VÍNCULO PROTETOR", "description": "A" * 400}

        candidate = mod.evaluate_spell_candidate(current, extracted)

        self.assertEqual(candidate["status"], "rejected")
        self.assertIn("description_too_short", candidate["reasons"])

    def test_spell_candidate_accepts_minute_leak_cleanup(self):
        mod = load_module()
        current = {
            "name": "RECUO ACELERADO",
            "classes": "Bruxo, Feiticeiro, Mago",
            "description": "Quando você conjura essa magia,\n\n: 1 minuto até a magia acabar, você pode realizar a ação de Disparada.",
        }
        extracted = {
            "name": "RECUO ACELERADO",
            "classes": None,
            "description": "Quando você conjura essa magia, até a magia acabar, você pode realizar a ação de Disparada.",
        }

        candidate = mod.evaluate_spell_candidate(current, extracted)

        self.assertEqual(candidate["status"], "accepted_candidate")
        self.assertEqual(candidate["proposed_changes"]["description"], extracted["description"])

    def test_item_candidate_preserves_existing_module_schema(self):
        mod = load_module()
        current = {
            "id": "guia-do-mestre-pocao-de-resistencia",
            "nome": "Poção de Resistência",
            "categoria": "Item mágico",
            "tipo": "Poção",
            "fonte": "Guia do Mestre",
            "pagina_livro": 203,
            "pagina_pdf": 204,
            "referencia": "203",
            "descricao": "Quando bebe esta poção, você ganha resistência a um tipo de dano.",
            "descricao_blocos": [],
        }
        extracted = {
            "nome": "POÇÃO DE RESISTÊNCIA",
            "categoria": "Poção",
            "tipo": None,
            "pagina_livro": None,
            "pagina_pdf": 204,
            "descricao": current["descricao"],
            "tabelas": [{"headers": ["d10", "Tipo de Dano"], "rows": [["1", "Ácido"]]}],
        }

        candidate = mod.evaluate_item_candidate(current, extracted)

        self.assertEqual(candidate["status"], "accepted_candidate")
        self.assertEqual(candidate["preserved_fields"]["categoria"], "Item mágico")
        self.assertEqual(candidate["preserved_fields"]["tipo"], "Poção")
        self.assertEqual(candidate["preserved_fields"]["pagina_livro"], 203)
        self.assertEqual(candidate["proposed_changes"]["descricao_blocos"][0]["type"], "table")

    def test_apply_spell_candidate_changes_only_description(self):
        mod = load_module()
        record = {"name": "VIAGEM PLANAR", "classes": "Clérigo", "description": "old"}
        candidate = {
            "name": "VIAGEM PLANAR",
            "status": "accepted_candidate",
            "proposed_changes": {"description": "new"},
        }

        changed = mod.apply_candidate_to_record(record, candidate, "spell")

        self.assertTrue(changed)
        self.assertEqual(record, {"name": "VIAGEM PLANAR", "classes": "Clérigo", "description": "new"})

    def test_apply_item_candidate_merges_table_without_deleting_paragraph(self):
        mod = load_module()
        record = {
            "nome": "Poção de Resistência",
            "descricao_blocos": [
                {"type": "paragraph", "text": "texto"},
                {"type": "table", "headers": ["old"], "rows": [["old"]]},
            ],
        }
        candidate = {
            "name": "POÇÃO DE RESISTÊNCIA",
            "status": "accepted_candidate",
            "proposed_changes": {
                "descricao_blocos": [
                    {"type": "table", "headers": ["d10", "Tipo de Dano"], "rows": [["1", "Ácido"]]}
                ]
            },
        }

        changed = mod.apply_candidate_to_record(record, candidate, "item")

        self.assertTrue(changed)
        self.assertEqual(record["descricao_blocos"][0], {"type": "paragraph", "text": "texto"})
        self.assertEqual(record["descricao_blocos"][1]["headers"], ["d10", "Tipo de Dano"])

    def test_apply_rejected_candidate_does_not_change_record(self):
        mod = load_module()
        record = {"name": "VIDÊNCIA", "description": "old"}
        candidate = {"name": "VIDÊNCIA", "status": "rejected", "proposed_changes": {"description": "new"}}

        changed = mod.apply_candidate_to_record(record, candidate, "spell")

        self.assertFalse(changed)
        self.assertEqual(record["description"], "old")

    def test_monster_candidate_rejects_incomplete_lore(self):
        mod = load_module()
        current = {
            "nome": "Aarakocra",
            "descricao": "A" * 2000,
            "idiomas": "Aarakocra, Auran",
            "acoes": ["Garra. texto", "Azagaia. texto"],
        }
        extracted = {
            "nome": "AARAKOCRA",
            "descricao": "A" * 300,
            "idiomas": "Auran",
            "acoes": [
                {"nome": "Garra", "descricao": "texto"},
                {"nome": "Azagaia", "descricao": "texto"},
            ],
        }

        candidate = mod.evaluate_monster_candidate(current, extracted)

        self.assertEqual(candidate["status"], "rejected")
        self.assertIn("description_too_short", candidate["reasons"])
        self.assertIn("lost_existing_idioma", candidate["reasons"])


if __name__ == "__main__":
    unittest.main()
