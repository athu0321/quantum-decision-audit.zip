import json
import unittest
from pathlib import Path
from sys import path
path.insert(0, str(Path(__file__).resolve().parents[1]))
from sensitivity import budget_sweep


class SensitivityTests(unittest.TestCase):
    def test_value_is_monotone_as_budget_grows(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "example.json").read_text())
        values = [row["value"] for row in budget_sweep(data, 0, 15)]
        self.assertEqual(values, sorted(values))


if __name__ == "__main__":
    unittest.main()
