import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "unified_template.html"
INDEX = ROOT / "index.html"


def template() -> str:
    return TEMPLATE.read_text(encoding="utf-8")


def index_html() -> str:
    return INDEX.read_text(encoding="utf-8")


def slice_fn(html: str, name: str) -> str:
    sig = f"function {name}"
    start = html.index(sig)
    brace = html.index("{", start)
    depth = 0
    for i in range(brace, len(html)):
        if html[i] == "{":
            depth += 1
        elif html[i] == "}":
            depth -= 1
            if depth == 0:
                return html[start:i + 1]
    raise AssertionError(f"Funcao {name} nao fechou chaves")


class CharacterSessionUITests(unittest.TestCase):
    def test_hp_panel_contains_combat_and_session_actions(self):
        body = slice_fn(template(), "renderHpPanel")
        self.assertIn('data-sheet-action="apply-damage"', body)
        self.assertIn('data-sheet-action="apply-healing"', body)
        self.assertIn('data-sheet-action="short-rest"', body)
        self.assertIn('data-sheet-action="long-rest"', body)
        self.assertIn('data-sheet-action="roll-death-save"', body)
        self.assertIn('data-sheet-action="drop-concentration"', body)
        self.assertIn('data-sheet-action="add-condition"', body)
        self.assertIn('data-sheet-action="remove-condition"', body)

    def test_header_contains_level_up_and_undo_actions(self):
        body = slice_fn(template(), "renderSheetEditor")
        self.assertIn('data-sheet-action="level-up"', body)
        self.assertIn('data-sheet-action="undo-level"', body)

    def test_handle_sheet_action_processes_session_and_level_actions(self):
        body = slice_fn(template(), "handleSheetAction")
        self.assertIn("action === 'apply-damage'", body)
        self.assertIn("action === 'apply-healing'", body)
        self.assertIn("action === 'short-rest'", body)
        self.assertIn("action === 'long-rest'", body)
        self.assertIn("action === 'roll-death-save'", body)
        self.assertIn("action === 'drop-concentration'", body)
        self.assertIn("action === 'add-condition'", body)
        self.assertIn("action === 'remove-condition'", body)
        self.assertIn("action === 'level-up'", body)
        self.assertIn("action === 'undo-level'", body)

    def test_bind_sheet_actions_supports_select_elements(self):
        body = slice_fn(template(), "bindSheetActions")
        self.assertIn("el.tagName === 'SELECT'", body)
        self.assertIn("el.onchange = event => handleSheetAction(event, el)", body)

    def test_index_html_has_all_modular_engines_injected(self):
        html = index_html()
        self.assertIn("D1Catalog", html)
        self.assertIn("D1Rules", html)
        self.assertIn("D1Effects", html)
        self.assertIn("D1Storage", html)
        self.assertIn("D1Migration", html)
        self.assertIn("D1SheetSession", html)
        self.assertIn("D1LevelUp", html)
        self.assertIn("D1SheetWizard", html)
        self.assertNotIn("__MODULAR_SCRIPTS__", html)
        self.assertNotIn("__RULESET_2024_DATA__", html)


if __name__ == "__main__":
    unittest.main()
