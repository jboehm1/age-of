// CI-only GUI driver. Never copied by the native installer or normal mod generator.
// Runs the regular local-player command API, not direct simulation mutations.
(function () {
    const originalInit = init;
    const workerTemplate = "units/gaul/support_civilian";
    const sourceTypes = { wood: "wood.tree", food: "food.fruit", stone: "stone.rock", metal: "metal.ore" };

    function ownStates() {
        return Engine.GuiInterfaceCall("GetPlayerEntities").map(id =>
            Engine.GuiInterfaceCall("GetEntityState", id)).filter(Boolean);
    }

    function snapshot(stage) {
        const sim = Engine.GuiInterfaceCall("GetSimulationState");
        const p = sim.players[Engine.GetPlayerID()];
        const workers = ownStates().filter(e => e.template === workerTemplate);
        const row = {
            stage, time: sim.timeElapsed,
            workers: workers.length, hp: workers.map(e => e.maxHitpoints),
            wood: p.resourceCounts.wood, food: p.resourceCounts.food,
            stone: p.resourceCounts.stone, metal: p.resourceCounts.metal,
            carrying: workers.flatMap(e => (e.resourceCarrying || []).map(load => ({ worker: e.id, ...load })))
        };
        warn("IRONWOOD_CI " + JSON.stringify(row));
        return row;
    }

    function visibleSources() {
        const sources = {};
        // This fixed test map uses fewer than 20,000 entities. Respect host LOS.
        for (let id = 1; id <= 20000; ++id) {
            const e = Engine.GuiInterfaceCall("GetEntityState", id);
            if (!e || e.visibility !== "visible" || !e.position || !e.resourceSupply ||
                e.resourceSupply.amount <= 0 || e.resourceSupply.killBeforeGather)
                continue;
            const type = e.resourceSupply.type;
            if (sourceTypes[type.generic] === type.generic + "." + type.specific)
                (sources[type.generic] ||= []).push(e);
        }
        return sources;
    }

    function gather(workers, type, sources) {
        const position = workers[0].position;
        const distance = e => (e.position.x - position.x) ** 2 + (e.position.z - position.z) ** 2;
        const target = sources[type]?.reduce((best, e) => distance(e) < distance(best) ? e : best);
        if (!target)
            throw Error("No visible " + sourceTypes[type] + " source");
        Engine.PostNetworkCommand({ type: "gather", entities: workers.map(e => e.id),
            target: target.id, queued: false, pushFront: false, formation: "special/formations/null" });
    }

    function drive() {
        try {
            if (Engine.GetPlayerID() !== 1)
                return;
            const own = ownStates();
            const workers = own.filter(e => e.template === workerTemplate);
            const centre = own.find(e => e.template === "structures/gaul/civil_centre");
            if (workers.length !== 3 || !centre || workers.some(e => !e.position))
                throw Error("Unexpected start roster");
            const before = snapshot("before");
            gather(workers, "wood", visibleSources());
            Engine.PostNetworkCommand({ type: "train", entities: [centre.id],
                template: workerTemplate, count: 1, metadata: {}, pushFront: false });
            let extended = false;
            let samples = 0;
            function sample() {
                try {
                    const row = snapshot("sample");
                    if (!extended && row.workers === 4 && row.food === before.food - 50 && row.wood > before.wood) {
                        const available = ownStates().filter(e => e.template === workerTemplate);
                        const sources = visibleSources();
                        snapshot("before-other-resources");
                        ["food", "stone", "metal"].forEach((type, i) => gather([available[i]], type, sources));
                        extended = true;
                    }
                    if (++samples < 440)
                        setTimeout(sample, 1000);
                } catch (e) {
                    warn("IRONWOOD_CI error " + e);
                }
            }
            setTimeout(sample, 1000);
        } catch (e) {
            warn("IRONWOOD_CI error " + e);
        }
    }

    init = function (...args) {
        const result = originalInit.apply(this, args);
        setTimeout(drive, 10000);
        return result;
    };
})();
