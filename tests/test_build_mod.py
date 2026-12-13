import json
from pathlib import Path
import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from tools.build_mod import build, ROOT

CIV = "simulation/data/civs/gaul.json"
WORKER = "simulation/templates/units/gaul/support_civilian.xml"


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.public = self.root / "public"
        self.public.mkdir()
        self.rules = json.loads((ROOT / "rules/first_slice.json").read_bytes())
        self.meta = {"name": "0ad", "version": "0.28.0"}
        self.roster = {"Code": "gaul", "StartEntities": [
            {"Template": "structures/gaul/civil_centre"},
            {"Template": "units/gaul/support_civilian", "Count": 4},
            {"Template": "units/gaul/infantry_spearman_b", "Count": 2},
            {"Template": "units/gaul/cavalry_javelineer_b"}]}
        self.xml = '<Entity parent="template_unit_support_civilian"><VisualActor><Actor>units/gaul/civilian.xml</Actor></VisualActor><Health><Max op="add">5</Max></Health></Entity>'
        self.fixture()

    def fixture(self):
        (self.public / "mod.json").write_text(json.dumps(self.meta))
        with zipfile.ZipFile(self.public / "public.zip", "w") as z:
            z.writestr(CIV, json.dumps(self.roster))
            z.writestr(WORKER, self.xml)

    def test_patch_and_preserve_actor(self):
        out = self.root / "out"
        build(self.public, out, self.rules)
        roster = json.loads((out / CIV).read_bytes())
        self.assertEqual([e["Count"] for e in roster["StartEntities"]], [1, 3, 1])
        worker = ET.parse(out / WORKER).getroot()
        self.assertEqual(worker.get("parent"), "template_unit_support_civilian")
        self.assertEqual(worker.findtext("VisualActor/Actor"), "units/gaul/civilian.xml")
        self.assertEqual(worker.findtext("Health/Max"), "25")
        self.assertNotIn("op", worker.find("Health/Max").attrib)
        self.assertEqual(worker.findtext("Cost/Resources/food"), "50")
        self.assertEqual(worker.findtext("Cost/BuildTime"), "25")
        self.assertEqual(worker.findtext("ResourceGatherer/Rates/wood.tree"), "0.39")
        self.assertEqual(worker.findtext("ResourceGatherer/Capacities/metal"), "10")

    def test_reproducibility(self):
        a, b = self.root / "a", self.root / "b"
        paths = build(self.public, a, self.rules)
        self.assertEqual(paths, build(self.public, b, self.rules))
        for p in paths: self.assertEqual((a / p).read_bytes(), (b / p).read_bytes())

    def test_wrong_version(self):
        self.meta["version"] = "0.27.0"
        self.fixture()
        with self.assertRaises(ValueError): build(self.public, self.root / "out", self.rules)
        self.assertFalse((self.root / "out").exists())

    def test_missing_scout(self):
        self.roster["StartEntities"].pop()
        self.fixture()
        with self.assertRaises(ValueError): build(self.public, self.root / "out", self.rules)

    def test_no_overwrite(self):
        out = self.root / "out"
        out.mkdir()
        with self.assertRaises(ValueError): build(self.public, out, self.rules)

    def test_unpacked_source(self):
        with zipfile.ZipFile(self.public / "public.zip") as z: z.extractall(self.public)
        (self.public / "public.zip").unlink()
        self.assertIn(WORKER, build(self.public, self.root / "out", self.rules))


if __name__ == "__main__": unittest.main()
