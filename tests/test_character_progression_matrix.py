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
    const LevelUp = require('./src/js/sheet_levelup.js');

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


class CharacterProgressionMatrixTests(unittest.TestCase):
    def test_all_12_classes_progress_to_level_20(self):
        script = """
        const classes = Catalog.instance.getClassesList();
        const results = [];

        classes.forEach(c => {
          const char = Wizard.createBlankCharacter2024(Catalog.instance);
          char.build.classId = c.id;
          char.identity.className = c.name;

          for (let lv = 1; lv < 20; lv++) {
            const prep = LevelUp.prepareLevelUp(char, Catalog.instance);
            const choices = { hpMode: 'fixed' };
            if (prep.requiresSubclass && prep.availableSubclasses.length > 0) {
              choices.subclassId = prep.availableSubclasses[0].id;
            }
            if (prep.isAsiLevel) {
              choices.abilityIncreases = { str: 1, con: 1 };
            }
            LevelUp.applyLevelUp(char, choices, Catalog.instance);
          }

          const stats = Rules.computeDerivedStats(char, Catalog.instance);
          results.push({
            classId: c.id,
            finalLevel: char.identity.level,
            hpMax: stats.hpMax,
            subclass: char.build.subclassId,
            proficiency: stats.proficiencyBonus,
            hasSpellcasting: Boolean(stats.spellcasting)
          });
        });

        console.log(JSON.stringify(results));
        """
        data = run_node_eval(script)
        self.assertEqual(len(data), 12, "Deve testar todas as 12 classes.")
        for row in data:
            self.assertEqual(row["finalLevel"], 20, f"Classe {row['classId']} não atingiu nível 20.")
            self.assertEqual(row["proficiency"], 6, f"Classe {row['classId']} bônus de proficiência deve ser 6 no nível 20.")
            self.assertTrue(row["subclass"], f"Classe {row['classId']} deve possuir subclasse desbloqueada.")
            self.assertGreater(row["hpMax"], 50, f"Classe {row['classId']} PV máximo inconsistente.")

    def test_all_48_subclasses_unlock_at_level_3(self):
        script = """
        const classes = Catalog.instance.getClassesList();
        let testedSubclassesCount = 0;

        classes.forEach(c => {
          c.subclasses.forEach(sub => {
            const char = Wizard.createBlankCharacter2024(Catalog.instance);
            char.build.classId = c.id;
            // Level 1 -> 2
            LevelUp.applyLevelUp(char, { hpMode: 'fixed' }, Catalog.instance);
            // Level 2 -> 3 (desbloqueio)
            const prep = LevelUp.prepareLevelUp(char, Catalog.instance);
            if (!prep.requiresSubclass) {
              throw new Error('Nível 3 deve requerer escolha de subclasse para ' + c.name);
            }
            LevelUp.applyLevelUp(char, { hpMode: 'fixed', subclassId: sub.id }, Catalog.instance);
            if (char.build.subclassId !== sub.id) {
              throw new Error('Subclasse não foi aplicada: ' + sub.id);
            }
            testedSubclassesCount++;
          });
        });

        console.log(JSON.stringify({ testedSubclassesCount }));
        """
        data = run_node_eval(script)
        self.assertEqual(data["testedSubclassesCount"], 48, "Todas as 48 subclasses devem desbloquear no nível 3.")


if __name__ == "__main__":
    unittest.main()
