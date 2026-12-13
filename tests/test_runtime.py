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

    def test_all_four_resources_require_carry_before_deposit(self):
        before = dict(self.before, time=0, metal=300, stone=300)
        after = dict(self.after, time=30000, metal=300, stone=300)
        wood_in_transit = dict(before, stage="sample", time=25000,
                               carrying=[{"type": "wood", "amount": 10, "max": 10}])
        other_start = dict(after, stage="before-other-resources")
        in_transit = dict(after, time=43000, carrying=[
            {"type": resource, "amount": 4, "max": 10}
            for resource in ("food", "stone", "metal")
        ])
        deposited = dict(after, time=60000, food=260, stone=310, metal=310)
        self.assertTrue(inspect(log(before, wood_in_transit, after, other_start,
                                    in_transit, deposited))["four_resource_gate"])
        self.assertFalse(inspect(log(before, wood_in_transit, after, other_start,
                                     deposited, in_transit))["four_resource_gate"])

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
