import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "unified_template.html"


def template() -> str:
    return TEMPLATE.read_text(encoding="utf-8")


def slice_fn(html: str, name: str) -> str:
    start = html.index(f"function {name}")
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


class FichaSheetP1Tests(unittest.TestCase):
    def test_apply_class_defaults_reads_real_schema_fields(self):
        body = slice_fn(template(), "applyClassDefaults")

        self.assertIn("data?.testes_resistencia", body)
        self.assertIn("data?.proficiencias_armadura", body)
        self.assertIn("data?.proficiencias_armas", body)
        self.assertIn("data?.proficiencias_ferramentas", body)
        self.assertNotIn("data.salvaguardas", body)
        self.assertNotIn("data.proficiencias.armaduras", body)
        self.assertNotIn("data.proficiencias.armas", body)

    def test_apply_species_defaults_uses_race_records(self):
        body = slice_fn(template(), "applySpeciesDefaults")

        self.assertIn("getRaceRecords()", body)
        self.assertNotIn("RACAS_CLASSES.items", body)

    def test_sheet_tabs_expose_all_panels(self):
        html = template()
        tabs_def_start = html.index("const SHEET_TABS")
        tabs_def_end = html.index("];", tabs_def_start)
        tabs_def = html[tabs_def_start:tabs_def_end]

        self.assertIn("['inventory'", tabs_def)
        self.assertIn("['notes'", tabs_def)

        render_tabs = slice_fn(html, "renderSheetTabs")
        self.assertIn("SHEET_TABS.map", render_tabs)
        self.assertNotIn("slice(0, 3)", render_tabs)
        self.assertNotIn("slice(0,3)", render_tabs)

    def test_compute_derived_tracks_pending_hp_gain_on_level_up(self):
        body = slice_fn(template(), "computeDerived")

        self.assertIn("pendingHpGain", body)
        self.assertIn("meta.lastLevel", body)
        self.assertIn("appliedLevel", body)

        derived_literal_start = body.index("sheet.derived = {")
        derived_literal_end = body.index("};", derived_literal_start)
        derived_literal = body[derived_literal_start:derived_literal_end]

        self.assertIn("pendingHpGain,", derived_literal)

    def test_default_sheet_seeds_meta_last_level(self):
        body = slice_fn(template(), "defaultSheet")

        self.assertIn("meta:", body)
        self.assertIn("lastLevel", body)

    def test_normalize_imported_sheet_pins_last_level(self):
        body = slice_fn(template(), "normalizeImportedSheet")

        self.assertIn("merged.meta.lastLevel", body)

    def test_render_hp_panel_offers_apply_gain_button(self):
        body = slice_fn(template(), "renderHpPanel")

        self.assertIn("pendingGain", body)
        self.assertIn("apply-pv-gain", body)
        self.assertIn("dismiss-pv-gain", body)

    def test_handle_sheet_action_applies_and_dismisses_pv_gain(self):
        body = slice_fn(template(), "handleSheetAction")

        self.assertIn("action === 'apply-pv-gain'", body)
        self.assertIn("action === 'dismiss-pv-gain'", body)
        self.assertIn("combat.hpMax", body)
        self.assertIn("meta.lastLevel", body)

    def test_portrait_panel_is_offline_first(self):
        body = slice_fn(template(), "renderPortraitPanel")

        self.assertNotIn("images.unsplash.com", body)
        self.assertNotIn("unsplash", body.lower())
        self.assertIn("portraitData", body)
        self.assertIn("uploadPortrait", body)

    def test_portrait_upload_handlers_defined(self):
        html = template()

        self.assertIn("window.uploadPortrait =", html)
        self.assertIn("window.clearPortrait =", html)


class FichaSheetSpellLanguageFixes(unittest.TestCase):
    def test_spell_helpers_defined(self):
        html = template()

        self.assertIn("function spellName(", html)
        self.assertIn("function spellLevel(", html)
        self.assertIn("function spellSchool(", html)

    def test_wizard_spell_block_uses_helpers_not_bare_nome(self):
        html = template()
        wizard_start = html.index("function renderWizardStep")
        wizard_end = html.index("function sheetField", wizard_start)
        wizard = html[wizard_start:wizard_end]

        self.assertIn("spellName(spell)", wizard)
        self.assertIn("spellLevel(spell)", wizard)
        self.assertIn("addWizardSpell('${esc(sname)}')", wizard)
        # The buggy bare references must be gone from the wizard spell buttons
        self.assertNotIn("addWizardSpell('${esc(spell.nome)}')", wizard)
        self.assertNotIn(">${esc(spell.nome)}</span>", wizard)

    def test_grimorio_tab_spell_lookup_uses_spellname(self):
        html = template()
        grimorio_start = html.index("function renderGrimorioTab")
        grimorio_end = html.index("function renderPortraitPanel", grimorio_start)
        grimorio = html[grimorio_start:grimorio_end]

        self.assertIn("canonicalName(spellName(s))", grimorio)
        self.assertIn("spellSchool(fullSpell)", grimorio)
        self.assertNotIn("canonicalName(s.nome) === canonicalName(sp.name", grimorio)
        self.assertNotIn("fullSpell?.escola", grimorio)

    def test_language_chips_component_replaces_text_field(self):
        html = template()

        self.assertIn("function renderLanguageChips(", html)
        self.assertIn("window.toggleLanguage =", html)
        self.assertIn("window.removeLanguage =", html)
        self.assertIn("window.addCustomLanguage =", html)
        # The old free-text field must be gone
        self.assertNotIn("origin.languagesText", html)


class FichaSheetCreationLimitsAndCustomBg(unittest.TestCase):
    def test_creation_helpers_defined(self):
        html = template()
        for fn in ["function getBackground(", "function effectiveFavored(",
                   "function classSpellLimit(", "function isCantrip(",
                   "function countSelectedSpells(", "function abilityValidation(",
                   "function renderBackgroundPanel(", "function ensureCustomBackground("]:
            self.assertIn(fn, html, f"missing {fn}")

    def test_custom_background_option_in_dropdown(self):
        html = template()
        bg_start = html.index("function backgroundOptions()")
        bg_end = html.index("}", html.index("return list;", bg_start))
        body = html[bg_start:bg_end]
        self.assertIn("CUSTOM_BG_KEY", body)

    def test_custom_background_handlers(self):
        html = template()
        self.assertIn("window.setAbilityMethod =", html)
        self.assertIn("window.toggleCustomFavored =", html)
        self.assertIn("window.toggleCustomSkill =", html)

    def test_wizard_spell_block_enforces_caps(self):
        html = template()
        # Tokens especificos da logica de limite de magias no wizard
        self.assertIn("classSpellLimit(sheet.identity.className)", html)
        self.assertIn("countSelectedSpells(sheet)", html)
        self.assertIn("cantripCap", html)
        self.assertIn("atLeveledCap", html)
        self.assertIn("atCantripCap", html)
        self.assertIn("limitLabel", html)

    def test_ability_method_panel_present(self):
        html = template()
        self.assertIn("window.setAbilityMethod", html)
        # Validation references the three methods
        for token in ["'standard'", "'pointbuy'", "'manual'"]:
            self.assertIn(token, html)

    def test_apply_handlers_resolve_custom_background(self):
        html = template()
        feats = html.index("action === 'apply-bg-features'")
        equip = html.index("action === 'apply-bg-equipment'")
        # Both handlers must resolve via getBackground (not findBackgroundData(dataset))
        feats_block = html[feats:equip]
        equip_block = html[equip:html.index("} else if", equip)]
        self.assertIn("getBackground(sheetState.current)", feats_block)
        self.assertIn("getBackground(sheetState.current)", equip_block)
        self.assertNotIn("findBackgroundData(bgName)", feats_block + equip_block)

    def test_beta_notice_replaces_alpha(self):
        html = template()
        self.assertIn("Versão beta", html)
        self.assertNotIn("Versão alfa", html)


if __name__ == "__main__":
    unittest.main()
