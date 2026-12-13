import json
from pathlib import Path
import unittest
import xml.etree.ElementTree as ET

from tools.military import generate_military


RULES = json.loads((Path(__file__).resolve().parents[1] / "rules/military.json").read_bytes())
BASE = "simulation/templates"


class MilitaryGenerationTests(unittest.TestCase):
    @staticmethod
    def read_fixture(path):
        if path.startswith("art/actors/"):
            return b"<actor/>"
        return b'<Entity parent="base"><VisualActor><Actor>base.xml</Actor></VisualActor></Entity>'

    def setUp(self):
        self.barracks = f"{BASE}/structures/gaul/barracks.xml"
        construction = {
            self.barracks: b'<Entity parent="base"><Cost><BuildTime>45</BuildTime></Cost></Entity>'
        }
        self.output = generate_military(self.read_fixture, construction, "gaul", RULES)

    def test_spear_replaces_upstream_combat_rules_and_worker_components(self):
        spear = ET.fromstring(self.output[f"{BASE}/units/gaul/infantry_spearman_b.xml"])
        self.assertEqual(spear.findtext("VisualActor/Actor"), "base.xml")
        self.assertEqual(spear.findtext("Attack/Melee/Bonuses/IronwoodCounter/Classes"), "Cavalry")
        self.assertEqual(spear.findtext("Attack/Melee/Bonuses/IronwoodCounter/Multiplier"), "3")
        self.assertEqual(spear.find("Attack/Melee/Bonuses").get("replace"), "")
        for component in ("Builder", "ResourceGatherer", "Promotion"):
            self.assertEqual(spear.find(component).get("disable"), "")

    def test_barracks_keeps_construction_changes_and_replaces_trainer_list(self):
        barracks = ET.fromstring(self.output[self.barracks])
        self.assertEqual(barracks.findtext("Cost/BuildTime"), "45")
        self.assertEqual(barracks.find("Trainer/Entities").get("replace"), "")
        self.assertEqual(barracks.findtext("Trainer/Entities").split(), [
            "units/gaul/infantry_swordsman_b",
            "units/gaul/infantry_spearman_b",
            "units/gaul/champion_infantry_swordsman",
        ])
        champion = ET.fromstring(self.output[f"{BASE}/units/gaul/champion_infantry_swordsman.xml"])
        self.assertEqual(champion.find("Identity/Requirements/Techs").get("replace"), "")
        self.assertEqual(champion.findtext("Identity/Requirements/Techs"), "phase_crown")
