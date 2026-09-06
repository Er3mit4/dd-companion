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
    const Session = require('./src/js/sheet_session.js');
    const Effects = require('./src/js/effects.js');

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


class CharacterCombatSessionTests(unittest.TestCase):
    def test_damage_absorbs_temp_hp_first(self):
        script = """
        const char = Wizard.createBlankCharacter2024(Catalog.instance);
        const stats = Rules.computeDerivedStats(char, Catalog.instance);
        char.session.hp.current = 20;
        char.session.hp.temp = 8;

        const res = Session.applyDamage(char, stats, 12);
        console.log(JSON.stringify({
          tempLeft: char.session.hp.temp,
          currentLeft: char.session.hp.current,
          damageDealt: res.damageDealt
        }));
        """
        data = run_node_eval(script)
        # 12 de dano em 8 temp e 20 atual -> 0 temp e 16 atual
        self.assertEqual(data["tempLeft"], 0)
        self.assertEqual(data["currentLeft"], 16)
        self.assertEqual(data["damageDealt"], 12)

    def test_death_saves_mechanics(self):
        script = """
        const char = Wizard.createBlankCharacter2024(Catalog.instance);
        char.session.hp.current = 0;

        // 1. Falha crítica com 1 natural
        const roll1 = Session.rollDeathSave(char, 1);
        // 2. Falha normal com 7
        const roll2 = Session.rollDeathSave(char, 7);

        console.log(JSON.stringify({
          failuresAfterCriticalAndNormal: char.session.deathSaves.failures,
          isDead: roll2.isDead
        }));
        """
        data = run_node_eval(script)
        # 1 natural (+2 falhas) + 7 (+1 falha) = 3 falhas = morto
        self.assertEqual(data["failuresAfterCriticalAndNormal"], 3)
        self.assertTrue(data["isDead"])

    def test_death_save_nat_20_revives_to_1_hp(self):
        script = """
        const char = Wizard.createBlankCharacter2024(Catalog.instance);
        char.session.hp.current = 0;
        char.session.deathSaves = { successes: 1, failures: 2 };

        const res = Session.rollDeathSave(char, 20);
        console.log(JSON.stringify({
          outcome: res.outcome,
          hpCurrent: char.session.hp.current,
          failures: char.session.deathSaves.failures
        }));
        """
        data = run_node_eval(script)
        self.assertEqual(data["outcome"], "critical_success")
        self.assertEqual(data["hpCurrent"], 1)
        self.assertEqual(data["failures"], 0)

    def test_concentration_check_and_interruption(self):
        script = """
        const char = Wizard.createBlankCharacter2024(Catalog.instance);
        const stats = Rules.computeDerivedStats(char, Catalog.instance);
        char.session.hp.current = 30;

        Effects.setConcentration(char, 'spell-bencao', 'Bênção');

        // Dano de 26 -> CD de concentração deve ser max(10, floor(26/2)) = 13
        const dmgRes = Session.applyDamage(char, stats, 26);

        // Incapacitado encerra concentração
        Effects.applyCondition(char, 'cond-incapacitado');

        console.log(JSON.stringify({
          dc: dmgRes.concentrationDC,
          checkRequired: dmgRes.concentrationCheckRequired,
          activeConcentrationAfterIncapacitated: char.session.concentration
        }));
        """
        data = run_node_eval(script)
        self.assertEqual(data["dc"], 13)
        self.assertTrue(data["checkRequired"])
        self.assertIsNone(data["activeConcentrationAfterIncapacitated"])

    def test_short_and_long_rest_recovery(self):
        script = """
        const char = Wizard.createBlankCharacter2024(Catalog.instance);
        char.identity.level = 6;
        char.build.classId = 'classe-bruxo';
        const stats = Rules.computeDerivedStats(char, Catalog.instance);

        char.session.hp.current = 10;
        char.session.hitDice = { total: 6, spent: 4 };
        char.session.spellSlotsExpended = { 3: 2 }; // Gastou 2 slots de pacto
        Effects.applyCondition(char, 'cond-exaustao', 2);

        // 1. Descanso Curto (Bruxo recupera slots de pacto)
        Session.shortRest(char, stats, 2, [8, 7]); // Gasta 2 dados de vida curando
        const pactSlotsAfterShortRest = char.session.spellSlotsExpended;

        // 2. Descanso Longo (recupera PV total, metade dos dados de vida totais (3), reduz exaustão)
        Session.longRest(char, stats);

        console.log(JSON.stringify({
          pactSlotsRecoveredInShortRest: Object.keys(pactSlotsAfterShortRest).length === 0,
          hpAfterLongRest: char.session.hp.current,
          hpMax: stats.hpMax,
          remainingSpentDice: char.session.hitDice.spent,
          exhaustionAfterLongRest: Effects.getExhaustionLevel(char)
        }));
        """
        data = run_node_eval(script)
        self.assertTrue(data["pactSlotsRecoveredInShortRest"])
        self.assertEqual(data["hpAfterLongRest"], data["hpMax"])
        self.assertEqual(data["remainingSpentDice"], 3) # 6 gastos antes? total 6, 6 - min(6, 4-3)=1 or 6-3=3
        self.assertEqual(data["exhaustionAfterLongRest"], 1) # Reduziu de 2 para 1


if __name__ == "__main__":
    unittest.main()
