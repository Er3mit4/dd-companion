import unittest
import subprocess
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run_node_eval(script: str) -> dict:
    full_script = f"""
    const fs = require('fs');
    const Catalog = require('./src/js/catalog.js');
    const Storage = require('./src/js/storage.js');
    const Migration = require('./src/js/migration.js');

    const ruleset2024 = JSON.parse(fs.readFileSync('./Ficha/ruleset_2024.json', 'utf8'));
    const spells = JSON.parse(fs.readFileSync('./Grimorio/spells.json', 'utf8'));
    const items = JSON.parse(fs.readFileSync('./Arsenal/arsenal.json', 'utf8'));
    Catalog.instance.init({{ spells, items, ruleset2024 }});

    // Mock localStorage em Node
    const storageMap = new Map();
    global.localStorage = {{
      getItem: (k) => storageMap.get(k) || null,
      setItem: (k, v) => storageMap.set(k, String(v)),
      removeItem: (k) => storageMap.delete(k),
      clear: () => storageMap.clear()
    }};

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


class CharacterStorageTests(unittest.TestCase):
    def test_save_increments_revision_and_retrieves(self):
        script = """
        (async () => {
          const store = new Storage.ResilientCharacterStore('test-key');
          const char = { id: 'c1', identity: { name: 'Herói' } };
          const saved1 = await store.save(char);
          const saved2 = await store.save(saved1);
          const fetched = await store.get('c1');

          console.log(JSON.stringify({
            rev1: saved1.meta.revision,
            rev2: saved2.meta.revision,
            fetchedName: fetched.identity.name,
            version: fetched.meta.schemaVersion
          }));
        })();
        """
        data = run_node_eval(script)
        self.assertEqual(data["rev1"], 1)
        self.assertEqual(data["rev2"], 2)
        self.assertEqual(data["fetchedName"], "Herói")
        self.assertEqual(data["version"], "v2")

    def test_corrupted_storage_safeguard_prevents_silent_wiping(self):
        script = """
        (async () => {
          const store = new Storage.ResilientCharacterStore('corrupted-key');
          // Simula corrupção de storage (ex: escrita truncada)
          global.localStorage.setItem('corrupted-key', '{ corrupt json ...');
          const read = store.readAll();
          const hasCorruptFlag = store.hasCorruptedData;

          let writeBlocked = false;
          try {
            store.writeAll([{ id: 'novo' }]);
          } catch (err) {
            writeBlocked = true;
          }

          console.log(JSON.stringify({
            readCount: read.length,
            hasCorruptFlag,
            writeBlocked
          }));
        })();
        """
        data = run_node_eval(script)
        self.assertEqual(data["readCount"], 0)
        self.assertTrue(data["hasCorruptFlag"])
        self.assertTrue(data["writeBlocked"])

    def test_migration_v1_to_v2_preserves_everything(self):
        script = """
        const legacy = {
          id: 'leg-1',
          identity: { name: 'Eldrin', className: 'Mago', level: 2 },
          origin: { race: 'Elfo', background: 'Sábio' },
          abilities: { int: { total: 16 } },
          equipment: [{ name: 'Adaga', quantity: 2, equipped: true }],
          combat: { hpCurrent: 12, hpMax: 12 },
          notes: 'Grimório antigo de família'
        };
        const v2 = Migration.migrateV1ToV2(legacy, Catalog.instance);
        console.log(JSON.stringify({
          id: v2.id,
          version: v2.meta.schemaVersion,
          name: v2.identity.name,
          inventoryCount: v2.inventory.length,
          firstItemId: v2.inventory[0].entityId,
          hasInstanceId: Boolean(v2.inventory[0].instanceId),
          legacyNotes: v2.unresolvedLegacyData.originalV1.notes
        }));
        """
        data = run_node_eval(script)
        self.assertEqual(data["id"], "leg-1")
        self.assertEqual(data["version"], "v2")
        self.assertEqual(data["name"], "Eldrin")
        self.assertEqual(data["inventoryCount"], 1)
        self.assertEqual(data["firstItemId"], "livro-do-jogador-arma-adaga")
        self.assertTrue(data["hasInstanceId"])
        self.assertEqual(data["legacyNotes"], "Grimório antigo de família")


if __name__ == "__main__":
    unittest.main()
