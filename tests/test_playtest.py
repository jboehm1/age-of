import json
from pathlib import Path
import tempfile
import unittest
from tools.check_playtest import inspect


class PlaytestTest(unittest.TestCase):
    def run_fixture(self, *, mismatch=False, no_orders=False, no_mod=False, short=False, hash_mismatch=False):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            data = {"matchID": "match-42", "map": "maps/random/alpine_lakes",
                    "settings": {"Seed": 42, "PlayerData": [
                        {"Name": "IronwoodHost", "AI": False},
                        {"Name": "IronwoodGuest", "AI": False}]},
                    "mods": [{"name": "ironwood" if not no_mod else "public", "version": "0.1.0"}]}
            orders = "" if no_orders else (
                'turn 10 200\ncmd 1 {"type":"gather","entities":[4],"target":9}\nend\n'
                'turn 12 200\ncmd 1 {"type":"train","template":"units/gaul/support_civilian","count":1}\nend\n')
            replay = "start " + json.dumps(data) + "\n" + "turn 0 200\nend\nhash sample-digest\n" + orders + "turn " + ("35" if short else "150") + " 200\nend\n"
            host, client = root / "host.txt", root / "client.txt"
            host.write_text(replay, encoding="utf-8")
            guest_replay = replay.replace('"target":9', '"target":8') if mismatch else replay
            if hash_mismatch:
                guest_replay = guest_replay.replace("hash sample-digest", "hash different-digest")
            client.write_text(guest_replay, encoding="utf-8")
            return inspect(host, client)

    def test_orders_replicated(self):
        r = self.run_fixture()
        self.assertTrue(r["network_gate"])
        self.assertTrue(r["orders_gate"])

    def test_mismatch_rejected(self):
        self.assertFalse(self.run_fixture(mismatch=True)["network_gate"])

    def test_same_commands_with_state_divergence_fail(self):
        self.assertFalse(self.run_fixture(hash_mismatch=True)["network_gate"])

    def test_no_orders_not_interactive_pass(self):
        r = self.run_fixture(no_orders=True)
        self.assertTrue(r["network_gate"])
        self.assertFalse(r["orders_gate"])

    def test_wrong_mod_rejected(self):
        self.assertFalse(self.run_fixture(no_mod=True)["network_gate"])

    def test_not_enough_simulation_after_training(self):
        self.assertFalse(self.run_fixture(short=True)["orders_gate"])


if __name__ == "__main__":
    unittest.main()
