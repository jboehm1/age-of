import hashlib
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from tools.package_mod import package


class PackageTest(unittest.TestCase):
    def test_build_manifest_and_install_layout(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            mod = root / "ironwood"
            mod.mkdir()
            metadata = b'{"name":"ironwood"}'
            (mod / "mod.json").write_bytes(metadata)
            manifest = {"output_sha256": {"mod.json": hashlib.sha256(metadata).hexdigest()}}
            (mod / "ironwood-build.json").write_text(json.dumps(manifest), encoding="utf-8")
            notice = root / "copyright"
            notice.write_bytes(b"upstream notice")
            output = root / "playtest.zip"

            package(mod, output, notice, "a" * 40)
            with zipfile.ZipFile(output) as archive:
                self.assertEqual(archive.read("ironwood/mod.json"), metadata)
                self.assertEqual(json.loads(archive.read("ironwood/ironwood-build.json")), manifest)
                self.assertEqual(archive.read("0ad-data-copyright.txt"), b"upstream notice")
                self.assertIn(b"0.28.0", archive.read("PLAY.txt"))

            native = root / "ironwood.pyromod"
            package(mod, native, notice, "a" * 40)
            with zipfile.ZipFile(native) as archive:
                self.assertEqual(archive.read("mod.json"), metadata)
                self.assertEqual(json.loads(archive.read("ironwood-build.json")), manifest)
                self.assertEqual(archive.read("0ad-data-copyright.txt"), b"upstream notice")
                self.assertNotIn("ironwood/mod.json", archive.namelist())
                self.assertIsNone(archive.testzip())
            duplicate = root / "duplicate.pyromod"
            package(mod, duplicate, notice, "a" * 40)
            self.assertEqual(native.read_bytes(), duplicate.read_bytes())

            (mod / "mod.json").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError, "differs from the build manifest"):
                package(mod, root / "invalid.zip", notice, "a" * 40)
