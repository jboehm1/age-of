import json
from pathlib import Path
import struct
import tempfile
import unittest
import zipfile
import zlib
from tools.check_evidence import EXPECTED, inspect_evidence, png_size


def png():
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00\x10\x20\x30")) + chunk(b"IEND", b""))


class EvidenceTest(unittest.TestCase):
    def fixture(self, *, frame=True, turn=8, mod=True):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "run.zip"
            with zipfile.ZipFile(path, "w") as z:
                z.writestr("git-commit.txt", "a" * 40)
                z.writestr("packages.txt", "0ad\t0.28.0-3~bpo13+1\n")
                z.writestr("ironwood-build.json", json.dumps({"output_sha256": {k: "b" * 64 for k in EXPECTED}, "rules_sha256": "c" * 64}))
                if frame:
                    z.writestr("frame-1.png", png())
                z.writestr("replay-commands.txt", 'start ' + json.dumps({"mods": [["ironwood" if mod else "public", "0.1.0"]]}) + f"\nturn {turn} 200\n")
            return inspect_evidence(path)

    def test_gate_requires_frame_and_advanced_replay_and_mod(self):
        self.assertTrue(self.fixture()["capture_gate"])
        self.assertFalse(self.fixture(frame=False)["capture_gate"])
        self.assertFalse(self.fixture(turn=0)["capture_gate"])
        self.assertFalse(self.fixture(mod=False)["capture_gate"])

    def test_truncated_png_rejected(self):
        self.assertIsNone(png_size(png()[:24]))

    def test_visual_review_always_required(self):
        self.assertTrue(self.fixture()["visual_review_required"])


if __name__ == "__main__":
    unittest.main()
