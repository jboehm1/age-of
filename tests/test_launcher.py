import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import sys
# The launcher is also executable as python tools/play.py.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from play import install_overlay, launch_args, default_mods_dir


class LauncherTest(unittest.TestCase):
    def test_solo_and_host_distinct(self):
        solo = launch_args("/engine", "solo")
        host = launch_args("/engine", "host")
        self.assertIn("-autostart-ai=2:petra", solo)
        self.assertNotIn("-autostart-ai=2:petra", host)
        self.assertIn("-autostart-host-players=2", host)
        self.assertIn("-mod=ironwood", solo)

    def test_join_needs_address(self):
        with self.assertRaises(ValueError):
            launch_args("/engine", "join")
        self.assertIn("-autostart-client=192.168.1.2", launch_args("/engine", "join", address="192.168.1.2"))

    def test_platform_paths(self):
        home = Path("/home/test")
        self.assertEqual(default_mods_dir("darwin", home), home / "Library/Application Support/0ad/mods")
        self.assertEqual(default_mods_dir("win32", home), home / "Documents/My Games/0ad/mods")

    def test_idempotent_install_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            def fake_build(public, output, rules):
                output.mkdir()
                (output / "mod.json").write_text(json.dumps(rules))
                return ["mod.json"]
            with patch("play.build", side_effect=fake_build):
                path = install_overlay(root, root / "mods", {"version": 1})
                self.assertEqual(install_overlay(root, root / "mods", {"version": 1}), path)
                with self.assertRaises(ValueError):
                    install_overlay(root, root / "mods", {"version": 2})
                self.assertEqual(json.loads((path / "mod.json").read_text()), {"version": 1})

    def test_invalid_mode(self):
        with self.assertRaises(ValueError):
            launch_args("/engine", "other")


if __name__ == "__main__":
    unittest.main()
