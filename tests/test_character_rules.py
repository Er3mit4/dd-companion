import unittest
import subprocess
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_node_eval(script: str) -> dict:
    full_script = f"""
    const fs = require('fs');
    const Catalog = require('./src/js/catalog.js');
    const Rules = require('./src/js/rules.js');
    const Wizard = require('./src/js/sheet_wizard.js');

    const ruleset2024 = JSON.parse(fs.readFileSync('./Ficha/ruleset_2024.json', 'utf8'));
    const spells = JSON.parse(fs.readFileSync('./Grimorio/spells.json', 'utf8'));
    const items = JSON.parse(fs.readFileSync('./Arsenal/arsenal.json', 'utf8'));
    Catalog.instance.init({{ spells, items, ruleset2024 }});

    {script}
    """
    res = subprocess.run(
        ["node", "-"],
        input=full_script,
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(ROOT)
    )
    if res.returncode != 0:
        raise RuntimeError(f"Node execution failed:\nSTDOUT: {res.stdout}\nSTDERR: {res.stderr}")
    return json.loads(res.stdout)


class CharacterRulesTests(unittest.TestCase):
    def test_ability_modifiers_and_proficiency_scaling(self):
        script = """
        const results = {
            mod8: Rules.abilityModifier(8),
            mod10: Rules.abilityModifier(10),
            mod15: Rules.abilityModifier(15),
            mod20: Rules.abilityModifier(20),
            prof1: Rules.proficiencyBonus(1),
            prof5: Rules.proficiencyBonus(5),
            prof9: Rules.proficiencyBonus(9),
            prof13: Rules.proficiencyBonus(13),
            prof17: Rules.proficiencyBonus(17),
            prof20: Rules.proficiencyBonus(20)
        };
        console.log(JSON.stringify(results));
        """
        data = run_node_eval(script)
        self.assertEqual(data["mod8"], -1)
        self.assertEqual(data["mod10"], 0)
        self.assertEqual(data["mod15"], 2)
        self.assertEqual(data["mod20"], 5)
        self.assertEqual(data["prof1"], 2)
        self.assertEqual(data["prof5"], 3)
        self.assertEqual(data["prof9"], 4)
        self.assertEqual(data["prof13"], 5)
        self.assertEqual(data["prof17"], 6)
        self.assertEqual(data["prof20"], 6)

    def test_barbarian_unarmored_defense(self):
        script = """
        const char = Wizard.createBlankCharacter2024(Catalog.instance);
        char.build.classId = 'classe-barbaro';
        char.build.baseScores = { str: 16, dex: 14, con: 16, int: 10, wis: 12, cha: 8 };
        char.build.backgroundBonuses = { str: 0, con: 0 };
        char.inventory = []; // Sem armadura
        const stats = Rules.computeDerivedStats(char, Catalog.instance);
        console.log(JSON.stringify({ ac: stats.armorClass, formula: stats.acFormulaName }));
        """
        data = run_node_eval(script)
        # 10 + DEX mod(2) + CON mod(3) = 15
        self.assertEqual(data["ac"], 15)
        self.assertIn("Defesa Sem Armadura", data["formula"])

    def test_monk_unarmored_defense(self):
        script = """
        const char = Wizard.createBlankCharacter2024(Catalog.instance);
        char.build.classId = 'classe-monge';
        char.build.baseScores = { str: 10, dex: 16, con: 12, int: 10, wis: 16, cha: 8 };
        char.build.backgroundBonuses = {};
        char.inventory = [];
        const stats = Rules.computeDerivedStats(char, Catalog.instance);
        console.log(JSON.stringify({ ac: stats.armorClass, formula: stats.acFormulaName }));
        """
        data = run_node_eval(script)
        # 10 + DEX mod(3) + WIS mod(3) = 16
        self.assertEqual(data["ac"], 16)
        self.assertIn("Monge", data["formula"])

    def test_armor_with_shield_calculations(self):
        script = """
        const char = Wizard.createBlankCharacter2024(Catalog.instance);
        char.build.baseScores = { str: 16, dex: 14, con: 14, int: 10, wis: 10, cha: 10 };
        char.build.backgroundBonuses = {};
        // Cota de malha (CA 16 pesada) + Escudo (+2)
        char.inventory = [
            { entityId: 'livro-do-jogador-armadura-cota-de-malha', equipped: true },
            { entityId: 'livro-do-jogador-armadura-escudo', equipped: true }
        ];
        const stats = Rules.computeDerivedStats(char, Catalog.instance);
        console.log(JSON.stringify({ ac: stats.armorClass, formula: stats.acFormulaName }));
        """
        data = run_node_eval(script)
        # 16 + 2 = 18
        self.assertEqual(data["ac"], 18)
        self.assertIn("Escudo", data["formula"])

    def test_spell_save_dc_and_attack_bonus(self):
        script = """
        const char = Wizard.createBlankCharacter2024(Catalog.instance);
        char.build.classId = 'classe-mago';
        char.identity.level = 5; // prof = 3
        char.build.baseScores = { str: 8, dex: 14, con: 12, int: 16, wis: 12, cha: 10 }; // int mod = +3
        char.build.backgroundBonuses = {};
        const stats = Rules.computeDerivedStats(char, Catalog.instance);
        console.log(JSON.stringify({
            dc: stats.spellcasting.spellSaveDc,
            bonus: stats.spellcasting.spellAttackBonus
        }));
        """
        data = run_node_eval(script)
        # DC = 8 + 3 (prof) + 3 (int mod) = 14
        self.assertEqual(data["dc"], 14)
        # Bonus = 3 + 3 = 6
        self.assertEqual(data["bonus"], 6)


if __name__ == "__main__":
    unittest.main()
