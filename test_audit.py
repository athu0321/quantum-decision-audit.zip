import json
import unittest
from pathlib import Path
from sys import path
path.insert(0, str(Path(__file__).resolve().parents[1]))
from audit import evaluate, solve, solve_qubo


class AuditTests(unittest.TestCase):
    def test_optimum_and_rejected_over_budget(self):
        data = json.loads((Path(__file__).resolve().parents[1] / "example.json").read_text())
        self.assertEqual(solve(data)["value"], 18)
        self.assertEqual(solve_qubo(data)["value"], solve(data)["value"])
        self.assertTrue(solve_qubo(data)["feasible"])
        self.assertFalse(evaluate(data, (1, 1, 1, 1))["feasible"])


if __name__ == "__main__":
    unittest.main()
