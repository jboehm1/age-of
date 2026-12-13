import json
import unittest
from tools.check_runtime import inspect


def log(*rows):
    return "\n".join("WARNING: IRONWOOD_CI " + json.dumps(row) for row in rows)


class RuntimeTest(unittest.TestCase):
    def setUp(self):
        self.before = {"stage": "before", "workers": 3, "hp": [25, 25, 25], "wood": 300, "food": 300}
        self.after = {"stage": "sample", "workers": 4, "hp": [25] * 4, "wood": 310, "food": 250}

    def test_completed_actions(self):
        self.assertTrue(inspect(log(self.before, self.after))["runtime_gate"])

    def test_command_only_not_enough(self):
        self.assertFalse(inspect(log(self.before) + "\nIRONWOOD_CI orders submitted")["runtime_gate"])

    def test_no_deposit_rejected(self):
        self.assertFalse(inspect(log(self.before, dict(self.after, wood=300)))["runtime_gate"])

    def test_wrong_hp_rejected(self):
        self.assertFalse(inspect(log(dict(self.before, hp=[30] * 3), self.after))["runtime_gate"])

    def test_error_rejected(self):
        self.assertFalse(inspect(log(self.before, self.after) + "\nIRONWOOD_CI error test")["runtime_gate"])


if __name__ == "__main__":
    unittest.main()
