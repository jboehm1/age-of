"""Generate Ironwood's age and economy rules on top of pinned R28 schemas."""
from collections import defaultdict
import xml.etree.ElementTree as ET


TECH_DIR = "simulation/data/technologies"
TEMPLATE_DIR = "simulation/templates"
PHASE_BRANCH = 'if (cmpTechnologyManager.IsTechnologyResearched("phase_city"))'
EMBLEM_PATH = '"session/panel_phase_emblems_" + civPhase + ".png"'


def add_progression(config, civ, read, encode_json, files):
    structures = defaultdict(list)

    def put_technology(name, technology):
        files[f"{TECH_DIR}/{name}.json"] = encode_json(technology)

    hearth, *advancements = config["ages"]
    # R28's Village tech is auto-researched globally. Its faction variant gives
    # our faction a distinct label in the selection panel without altering it.
    put_technology(f'phase_{hearth["id"]}_{civ}', {
        "genericName": hearth["name"], "icon": hearth["icon"]
    })
    previous = f'phase_{hearth["id"]}'
    for age in advancements:
        phase = f'phase_{age["id"]}'
        technology_id = f"{phase}_{civ}"
        conditions = [{"civ": civ}]
        conditions.extend(
            {"entity": {"class": building, "number": count}}
            for building, count in age["buildings"].items()
        )
        buildings = " and ".join(f"{count} {building}" for building, count in age["buildings"].items())
        put_technology(technology_id, {
            "genericName": age["name"],
            "description": f'Advance to {age["name"]}.',
            "icon": age["icon"],
            "cost": age["cost"],
            "researchTime": age["seconds"],
            "requirements": {"all": conditions},
            "requirementsTooltip": f"Requires completed buildings: {buildings}.",
            "supersedes": previous,
            "replaces": [phase],
            "soundComplete": "interface/alarm/alarm_phase.xml",
            "tooltip": age["unlocks"],
        })
        previous = technology_id

    # Existing town/city references are inherited from the R28 civic centre.
    # The additional faction-specific tech is filtered by ownership civ.
    top_age = advancements[-1]
    put_technology(f'phase_{top_age["id"]}', {
        "genericName": top_age["name"], "icon": top_age["icon"]
    })
    structures["civil_centre"].append(previous)
    for name, technology in config["technologies"].items():
        producer = technology["producer"]
        technology_id = f"ironwood/{name}"
        structures[producer].append(technology_id)
        put_technology(technology_id, {
            key: value for key, value in technology.items() if key != "producer"
        })

    building_ages = config["building_ages"]
    for building in sorted(structures.keys() | building_ages.keys()):
        path = f"{TEMPLATE_DIR}/structures/{civ}/{building}.xml"
        tree = ET.fromstring(files[path] if path in files else read(path))
        if building in structures:
            _add_research(tree, structures[building])
        if building in building_ages:
            _set_building_age(tree, building_ages[building])
        if building == "wonder":
            # Wonders contribute to victory, without an automatic income stream.
            ET.SubElement(tree, "ResourceTrickle", {"disable": ""})
        ET.indent(tree)
        files[path] = ET.tostring(tree, encoding="utf-8", xml_declaration=True) + b"\n"

    # R28 computes the session's phase label from three hard-coded tech IDs.
    path = "simulation/components/GuiInterface.js"
    files[path] = _replace_once(read(path), PHASE_BRANCH,
        'if (cmpTechnologyManager.IsTechnologyResearched("phase_crown"))\n'
        '\t\t\t\tphase = "crown";\n\t\t\telse ' + PHASE_BRANCH)
    path = "gui/session/selection_details.js"
    files[path] = _replace_once(read(path), EMBLEM_PATH,
        '"session/panel_phase_emblems_" + (civPhase === "crown" ? "city" : civPhase) + ".png"')


def _add_research(tree, technologies):
    researcher = _ensure(tree, "Researcher")
    node = _ensure(researcher, "Technologies")
    node.set("datatype", "tokens")
    current = (node.text or "").split()
    node.text = " ".join(current + technologies)


def _set_building_age(tree, age):
    identity = _ensure(tree, "Identity")
    requirements = _ensure(identity, "Requirements")
    techs = _ensure(requirements, "Techs")
    techs.attrib.update({"datatype": "tokens", "replace": ""})
    techs.text = f"phase_{age}"
    if age == "town":
        # The inherited visibility class also informs Petra's phase planning.
        classes = _ensure(identity, "VisibleClasses")
        classes.set("datatype", "tokens")
        classes.text = " ".join((classes.text or "").split() + ["-Village", "Town"])


def _ensure(parent, name):
    node = parent.find(name)
    return node if node is not None else ET.SubElement(parent, name)


def _replace_once(source, old, new):
    old, new = old.encode(), new.encode()
    if source.count(old) != 1:
        raise ValueError(f"Unexpected R28 source for progression override: {old.decode()}")
    return source.replace(old, new)
