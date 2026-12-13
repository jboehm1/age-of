Engine.LoadLibrary("rmgen");

export function* generateMap(mapSettings)
{
    globalThis.g_Map = new RandomMap(3, "new_alpine_grass_d");
    const place = (template, player, x, z) =>
        g_Map.placeEntityAnywhere(template, player, new Vector2D(x, z), player === 1 ? 0 : Math.PI);

    place("structures/gaul/civil_centre", 1, 50, 95);
    place("structures/gaul/civil_centre", 2, 140, 95);
    place("structures/gaul/barracks", 1, 35, 95);

    // Gaps exceed unit sight. Nothing engages before the driver orders an attack.
    place("units/gaul/infantry_spearman_b", 1, 67, 55);
    place("units/gaul/cavalry_swordsman_b", 2, 95, 55);
    place("units/gaul/infantry_spearman_b", 1, 67, 105);
    place("units/gaul/infantry_swordsman_b", 2, 95, 105);
    place("units/gaul/infantry_archer_b", 1, 67, 155);
    place("units/gaul/infantry_spearman_b", 2, 95, 155);

    return g_Map;
}
