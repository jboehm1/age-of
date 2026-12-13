"""Supply Ironwood match defaults through the engine's settings registry."""

import json


def generate_match_settings(read):
    population_path = "simulation/data/settings/population_capacities.json"
    speed_path = "simulation/data/settings/game_speeds.json"
    speed_attribute_path = "gamesettings/attributes/GameSpeed.js"
    population = json.loads(read(population_path))
    player_cap = next(cap for cap in population["Data"] if cap["Name"] == "player")
    player_cap["Options"] = {"List": [75, 100, 150, 200], "Default": 200}

    speeds = json.loads(read(speed_path))
    for option in speeds["Data"]:
        option.pop("Default", None)
        if option["Speed"] == 2:
            option.update(Title="Enhanced (2×)", Default=True)
    speeds["Data"].extend([
        {"Speed": 1.7, "Title": "Classic (1.7×)"},
        {"Speed": 2.5, "Title": "Faster (2.5×)"},
    ])
    speeds["Data"].sort(key=lambda option: option["Speed"])

    speed_attribute = read(speed_attribute_path)
    old_default = b"this.gameSpeed = 1;"
    if speed_attribute.count(old_default) != 1:
        raise ValueError("Unexpected R28 game speed setting")
    new_default = b'this.gameSpeed = this.getDefaultValue("GameSpeeds", "Speed");'
    return {
        population_path: (json.dumps(population, ensure_ascii=False, indent=2) + "\n").encode(),
        speed_path: (json.dumps(speeds, ensure_ascii=False, indent=2) + "\n").encode(),
        speed_attribute_path: speed_attribute.replace(old_default, new_default),
    }
