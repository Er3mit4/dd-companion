import unittest
import json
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

    def test_sheet_tabs_use_accessible_icons_without_inventory(self):
        html = template()
        tabs_def_start = html.index("const SHEET_TABS")
        tabs_def_end = html.index("];", tabs_def_start)
        tabs_def = html[tabs_def_start:tabs_def_end]

        self.assertNotIn("['inventory'", tabs_def)
        self.assertIn("['notes'", tabs_def)
        self.assertIn("'auto_awesome'", tabs_def)
        self.assertIn("'swords'", tabs_def)
        self.assertIn("'menu_book'", tabs_def)

        render_tabs = slice_fn(html, "renderSheetTabs")
        self.assertIn("SHEET_TABS.map", render_tabs)
        self.assertNotIn("slice(0, 3)", render_tabs)
        self.assertNotIn("slice(0,3)", render_tabs)
        self.assertIn('aria-label=', render_tabs)
        self.assertIn('material-symbols-outlined', render_tabs)

    def test_equipment_is_the_single_item_editor(self):
        html = template()
        self.assertNotIn("function renderEquipmentEditor", html)
        self.assertNotIn("sheetState.tab === 'inventory'", html)
        panel = slice_fn(html, "renderEquipmentPanel")
        self.assertIn("window.toggleEquipItem", panel)
        self.assertIn("window.setItemQty", panel)
        self.assertIn('type="checkbox"', panel)

    def test_equipped_weapons_and_magic_items_feed_combat_tab(self):
        html = template()
        attacks = slice_fn(html, "renderAttackEditor")
        equipped = slice_fn(html, "equippedCombatItems")
        self.assertIn("equippedCombatItems(sheet)", attacks)
        self.assertIn("Armas e itens mágicos equipados", attacks)
        self.assertIn("item.equipped", equipped)
        self.assertIn("card.dano", equipped)
        self.assertIn("card.raridade", equipped)

    def test_equipped_combat_item_is_compact_and_manual_attack_starts_empty(self):
        attacks = slice_fn(template(), "renderAttackEditor")
        self.assertIn("px-3 py-2.5", attacks)
        self.assertIn("truncate", attacks)
        self.assertIn("Nenhum ataque manual adicionado", attacks)
        self.assertNotIn("[{ name: '', bonus: '', damage: '', notes: '' }]", attacks)

    def test_item_weight_parser_preserves_portuguese_decimal_comma(self):
        html = template()
        parser = slice_fn(html, "parseItemWeight")
        derived = slice_fn(html, "computeDerived")
        panel = slice_fn(html, "renderEquipmentPanel")
        self.assertIn("replace(',', '.')", parser)
        self.assertIn("resolvedItemWeight(item)", derived)
        self.assertIn("item.weight = weight", derived)
        self.assertIn("resolvedItemWeight(item)", panel)
        self.assertNotIn("replace(/[^\\d.]/g, '')", html)

    def test_spell_summary_stays_in_one_mobile_row(self):
        summary = slice_fn(template(), "renderSpellcastingSummary")
        self.assertIn("grid grid-cols-3", summary)
        self.assertNotIn("md:grid-cols-3", summary)
        self.assertIn("text-[7px]", summary)

    def test_prepared_spells_are_checked_in_grimoire_and_shown_in_combat(self):
        html = template()
        grimoire = slice_fn(html, "renderGrimorioTab")
        attacks = slice_fn(html, "renderAttackEditor")
        prepared = slice_fn(html, "preparedSpellCards")
        self.assertIn("window.togglePreparedSpell", grimoire)
        self.assertIn('type="checkbox"', grimoire)
        self.assertIn("preparedSpellCards(sheet)", attacks)
        self.assertIn("Magias preparadas", attacks)
        self.assertIn("spell.prepared", prepared)
        self.assertIn("SPELLS.find", prepared)

    def test_equipped_and_prepared_checks_are_saved_immediately(self):
        html = template()
        persist = slice_fn(html, "persistCurrentSheet")
        self.assertIn("characterStore.save", persist)
        self.assertIn("computeDerived(sheetState.current)", persist)

        equip_start = html.index("window.toggleEquipItem = async")
        equip_end = html.index("// --- Modular spell", equip_start)
        self.assertIn("await persistCurrentSheet()", html[equip_start:equip_end])

        spell_start = html.index("window.togglePreparedSpell = async")
        spell_end = html.index("// --- Wizard spell", spell_start)
        self.assertIn("await persistCurrentSheet()", html[spell_start:spell_end])

    def test_entire_sheet_autosaves_and_save_button_becomes_export(self):
        html = template()
        render = slice_fn(html, "renderSheetApp")
        bindings = slice_fn(html, "bindSheetActions")
        actions = slice_fn(html, "handleSheetAction")
        self.assertIn("await persistCurrentSheet()", render)
        self.assertIn("el.onchange = async", bindings)
        self.assertIn("await persistCurrentSheet()", bindings)
        self.assertIn("await renderSheetApp()", bindings)
        self.assertNotIn('data-sheet-action="save-current"', html)
        self.assertNotIn("action === 'save-current'", actions)
        self.assertIn('data-sheet-action="export-current">Exportar JSON', html)

    def test_autosave_skips_unchanged_renders_and_does_not_block_ui_on_error(self):
        html = template()
        persist = slice_fn(html, "persistCurrentSheet")
        setter = slice_fn(html, "setSheetPath")
        self.assertIn("sheetDataFingerprint", persist)
        self.assertIn("persistedFingerprint", persist)
        self.assertIn("return false", persist)
        self.assertIn("try", persist)
        self.assertIn("catch", persist)
        self.assertNotIn("renderSheetApp", setter)

    def test_only_prepared_spells_with_attack_roll_feed_combat(self):
        html = template()
        prepared = slice_fn(html, "preparedSpellCards")
        detector = slice_fn(html, "spellUsesAttackRoll")
        self.assertIn("spellUsesAttackRoll(entry.card)", prepared)
        self.assertIn("ataques?", detector)
        self.assertIn("com\\s+magia", detector)
        self.assertIn("ataque\\s+de\\s+magia", detector)
        self.assertIn("Nenhuma magia preparada exige jogada de ataque", html)

    def test_sheet_rerender_preserves_page_and_list_scroll(self):
        html = template()
        capture = slice_fn(html, "captureSheetScroll")
        restore = slice_fn(html, "restoreSheetScroll")
        render = slice_fn(html, "renderSheetApp")
        self.assertIn("scrollTop", capture)
        self.assertIn("window.scrollY", capture)
        self.assertIn("el.scrollTop = position.top", restore)
        self.assertIn("window.scrollTo", restore)
        self.assertIn("captureSheetScroll(root)", render)
        self.assertIn("restoreSheetScroll(root, scrollSnapshot)", render)
        self.assertIn('data-sheet-scroll-key="grimoire-spells"', html)
        self.assertIn('data-sheet-scroll-key="equipment-items"', html)

    def test_compute_derived_tracks_pending_hp_gain_on_level_up(self):
        body = slice_fn(template(), "computeDerived")

        self.assertIn("pendingHpGain", body)
        self.assertIn("meta.lastLevel", body)
        self.assertIn("appliedLevel", body)

        derived_literal_start = body.index("sheet.derived = {")
        derived_literal_end = body.index("};", derived_literal_start)
        derived_literal = body[derived_literal_start:derived_literal_end]

        self.assertIn("pendingHpGain,", derived_literal)

    def test_hit_points_are_clamped_without_healing_zero_hp(self):
        html = template()
        derived = slice_fn(html, "computeDerived")
        normalize = slice_fn(html, "normalizeHitPoints")
        hp_panel = slice_fn(html, "renderHpPanel")
        self.assertIn("normalizeHitPoints(sheet, hpSuggested)", derived)
        self.assertIn("Math.min(max", normalize)
        self.assertIn("Math.max(0", normalize)
        self.assertIn("hadValidMax", normalize)
        self.assertNotIn("if (!sheet.combat.hpCurrent)", derived)
        self.assertIn('max="${max}"', hp_panel)
        self.assertIn('min="0"', hp_panel)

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
        self.assertIn("classSpellLimit(sheet.identity.className, characterLevel)", html)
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

    def test_spell_picker_filters_class_and_character_level(self):
        html = template()
        wizard_start = html.index("function renderWizardStep")
        wizard_end = html.index("function sheetField", wizard_start)
        wizard = html[wizard_start:wizard_end]
        self.assertIn("function eligibleSpellsForClass(", html)
        self.assertIn("spellNumericLevel(spell) <= rules.maxSpellLevel", html)
        self.assertIn("spellNumericLevel(a) - spellNumericLevel(b)", html)
        self.assertIn("eligibleSpellsForClass(sheet.identity.className, characterLevel)", wizard)
        self.assertNotIn("classSpells.length ? classSpells : SPELLS", wizard)
        self.assertNotIn("searchPool.slice", wizard)
        self.assertIn("searchPool.length", wizard)

    def test_spell_lists_are_not_silently_truncated(self):
        html = template()
        wizard_start = html.index("function renderWizardStep")
        wizard_end = html.index("function sheetField", wizard_start)
        wizard = html[wizard_start:wizard_end]
        grimoire_start = html.index("function renderGrimorioTab")
        grimoire_end = html.index("function renderPortraitPanel", grimoire_start)
        grimoire = html[grimoire_start:grimoire_end]
        self.assertNotIn(".slice(0, 20)", wizard)
        self.assertNotIn(".slice(0, 10)", grimoire)

    def test_class_and_racial_spells_are_separate(self):
        html = template()
        self.assertIn("function racialSpellCards(", html)
        self.assertIn("function renderRacialSpellPanel(", html)
        self.assertIn("Magias da classe", html)
        self.assertIn("Magias raciais", html)
        self.assertIn("window.selectRacialSpell =", html)
        self.assertIn("racialSpells: []", html)

    def test_dragonborn_does_not_restrict_wizard_spells(self):
        html = template()
        panel_start = html.index("function renderRacialSpellPanel")
        panel_end = html.index("function isCantrip", panel_start)
        panel = html[panel_start:panel_end]
        self.assertIn("canonicalName(raceName) === 'draconato'", panel)
        self.assertIn("não concede nem restringe magias", panel)

    def test_racial_spell_references_use_grimoire_canonical_names(self):
        spells = json.loads((ROOT / "Grimorio" / "spells.json").read_text(encoding="utf-8"))
        racial_cards = [spell for spell in spells if spell.get("racial_spellcasting")]
        self.assertTrue(racial_cards)
        self.assertTrue(all(source.get("race") for spell in racial_cards for source in spell["racial_spellcasting"]))
        self.assertFalse(any(source.get("race") == "Draconato" for spell in racial_cards for source in spell["racial_spellcasting"]))

    def test_racial_spell_cards_are_exposed_in_grimoire(self):
        html = template()
        self.assertIn("ORIGENS_RACIAIS", html)
        self.assertIn("Origem racial", html)
        self.assertIn("Magia racial", html)
        self.assertIn("racial-spell", html)

    def test_dragonborn_ancestries_are_available_without_affecting_other_races(self):
        data = json.loads((ROOT / "RacasClasses" / "racas_classes.json").read_text(encoding="utf-8"))
        expected = {
            "Ancestral Azul", "Ancestral Branco", "Ancestral Bronze", "Ancestral Cobre",
            "Ancestral Latão", "Ancestral Negro", "Ancestral Ouro", "Ancestral Prata",
            "Ancestral Verde", "Ancestral Vermelho",
        }
        for collection in (data["racas"], [item for item in data["items"] if item["tipo"] == "Raça"]):
            by_name = {race["nome"]: race for race in collection}
            self.assertEqual(expected, {item["nome"] for item in by_name["Draconato"]["sub_racas"]})
            for race_name in ("Humano", "Meio-Elfo", "Meio-Orc"):
                self.assertEqual([], by_name[race_name]["sub_racas"])

    def test_dragonborn_field_uses_specific_label(self):
        body = slice_fn(template(), "renderSubraceField")
        self.assertIn("Ancestralidade Dracônica", body)


class ModuleSortingTests(unittest.TestCase):
    def test_sort_control_is_next_to_module_stats(self):
        html = template()
        self.assertIn('id="stats"', html)
        self.assertIn('id="sort-control"', html)
        self.assertIn('id="sort-select"', html)

    def test_grimoire_sort_options_include_requested_fields(self):
        html = template()
        start = html.index("const SORT_OPTIONS")
        end = html.index("const sortByModule", start)
        options = html[start:end]
        for token in ["['nome', 'Nome (A–Z)']", "['nivel', 'Nível']", "['escola', 'Escola']", "['classe', 'Classe']"]:
            self.assertIn(token, options)

    def test_all_catalogs_default_to_alphabetical_order(self):
        html = template()
        start = html.index("const sortByModule")
        end = html.index("};", start)
        defaults = html[start:end]
        for module in ("grimorio", "arsenal", "bestiario", "racasclasses"):
            self.assertIn(f"{module}: 'nome'", defaults)


if __name__ == "__main__":
    unittest.main()
