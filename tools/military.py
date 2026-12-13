"""Generate Ironwood unit stats and training rosters for Pyrogenesis R28."""
import xml.etree.ElementTree as ET


TEMPLATES = "simulation/templates"
RESOURCES = ("food", "wood", "stone", "metal")
DAMAGE_TYPES = ("Hack", "Pierce", "Crush")


def element(root, path):
    node = root
    for part in path.split("/"):
        child = node.find(part)
        node = ET.SubElement(node, part) if child is None else child
    return node


def set_value(root, path, value, **attributes):
    node = element(root, path)
    node.clear()
    node.attrib.update(attributes)
    if value is not None:
        node.text = str(value)
    return node


def xml_bytes(tree):
    ET.indent(tree)
    return ET.tostring(tree, encoding="utf-8", xml_declaration=True) + b"\n"


def apply_unit_rules(tree, unit_id, unit):
    for path, value in {
        "Identity/GenericName": unit["name"],
        "Identity/SpecificName": unit["name"],
        "Identity/Tooltip": unit["description"],
        "Cost/Population": unit.get("population", 1),
        "Cost/BuildTime": unit["seconds"],
        "Health/Max": unit["hp"],
        "UnitMotion/WalkSpeed": unit["speed"],
    }.items():
        set_value(tree, path, value)
    set_value(tree, "Identity/Requirements/Techs", unit["age"], datatype="tokens", replace="")
    if unit_id.startswith(("infantry_", "cavalry_")):
        set_value(tree, "Identity/Classes", "-CitizenSoldier", datatype="tokens")
        removed_classes = "-Worker -Citizen" if unit_id.startswith("infantry_") else "-Citizen"
        set_value(tree, "Identity/VisibleClasses", removed_classes, datatype="tokens")
    for component in ("Builder", "ResourceGatherer", "Promotion", "Attack/Slaughter", "Attack/Capture"):
        set_value(tree, component, None, disable="")
    for resource in RESOURCES:
        cost = unit["resources"].get(resource, 0)
        set_value(tree, f"Cost/Resources/{resource}", cost)
        set_value(tree, f"Loot/{resource}", cost // 10)
    for damage_type in DAMAGE_TYPES:
        set_value(tree, f"Resistance/Entity/Damage/{damage_type}", unit["armor"][damage_type])

    attack = unit["attack"]
    attack_path = f"Attack/{attack['type']}"
    damage = set_value(tree, f"{attack_path}/Damage", None, replace="")
    for damage_type, amount in attack["damage"].items():
        ET.SubElement(damage, damage_type).text = str(amount)
    set_value(tree, f"{attack_path}/MaxRange", attack["range"])
    set_value(tree, f"{attack_path}/PrepareTime", attack["windup_ms"])
    set_value(tree, f"{attack_path}/RepeatTime", attack["reload_ms"])
    counter = attack.get("counter")
    if counter:
        bonuses = set_value(tree, f"{attack_path}/Bonuses", None, replace="")
        counter_bonus = ET.SubElement(bonuses, "IronwoodCounter")
        ET.SubElement(counter_bonus, "Classes").text = counter["class"]
        ET.SubElement(counter_bonus, "Multiplier").text = str(counter["multiplier"])
    else:
        set_value(tree, f"{attack_path}/Bonuses", None, disable="")


def generate_military(read, files, civ, military_rules):
    """Layer new stats over upstream units and existing generated structures."""
    if civ != "gaul" or military_rules.get("status") != "provisional":
        raise ValueError("Unsupported military ruleset or civilization")

    overlays = {}
    producers = {"civil_centre": [f"units/{civ}/support_civilian"]}
    for unit_id, unit in military_rules["units"].items():
        template = f"units/{civ}/{unit_id}"
        path = f"{TEMPLATES}/{template}.xml"
        if parent := unit.get("parent"):
            read(f"{TEMPLATES}/{parent}.xml")
            read(f"art/actors/{unit['actor']}")
            tree = ET.Element("Entity", parent=parent)
            set_value(tree, "Identity/Civ", civ)
            set_value(tree, "Identity/SelectionGroupName", template)
            set_value(tree, "Identity/Icon", unit["icon"])
            set_value(tree, "VisualActor/Actor", unit["actor"])
        else:
            tree = ET.fromstring(files[path] if path in files else read(path))
        apply_unit_rules(tree, unit_id, unit)
        overlays[path] = xml_bytes(tree)
        producers.setdefault(unit["producer"], []).append(template)

    for structure, roster in producers.items():
        path = f"{TEMPLATES}/structures/{civ}/{structure}.xml"
        tree = ET.fromstring(files[path] if path in files else read(path))
        set_value(tree, "Trainer/Entities", " ".join(roster), datatype="tokens", replace="")
        overlays[path] = xml_bytes(tree)
    return overlays
