import unittest
from tools.validate_build_contracts import validate_contracts


class BuildContractsTests(unittest.TestCase):
    def test_all_catalog_and_ruleset_contracts_pass(self):
        report = validate_contracts()
        self.assertEqual(report["status"], "PASS", f"Erros no contrato: {report['errors']}")
        self.assertEqual(report["errors"], [])
        counts = report["counts"]
        self.assertEqual(counts["spells"], 361)
        self.assertEqual(counts["items"], 527)
        self.assertEqual(counts["species_2024"], 10)
        self.assertEqual(counts["backgrounds_2024"], 16)
        self.assertEqual(counts["classes_2024"], 12)
        self.assertEqual(counts["subclasses_2024"], 48)
        self.assertEqual(counts["feats_2024"], 17)
        self.assertEqual(counts["weapon_masteries"], 8)
        self.assertEqual(counts["conditions"], 14)


if __name__ == "__main__":
    unittest.main()
