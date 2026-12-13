// CI-only GUI driver. Never copied by the native installer or normal mod generator.
// Runs the regular local-player command API, not direct simulation mutations.
(function () {
    const originalInit = init;
    const workerTemplate = "units/gaul/support_civilian";
    function ownStates() {
        return Engine.GuiInterfaceCall("GetPlayerEntities").map(id =>
            Engine.GuiInterfaceCall("GetEntityState", id)).filter(Boolean);
    }
    function workers() {
        return ownStates().filter(e => e.template === workerTemplate);
    }
    function snapshot(stage) {
        const sim = Engine.GuiInterfaceCall("GetSimulationState");
        const p = sim.players[Engine.GetPlayerID()];
        const w = workers();
        warn("IRONWOOD_CI " + JSON.stringify({
            stage: stage, time: sim.timeElapsed,
            workers: w.length, hp: w.map(e => e.maxHitpoints),
            wood: p.resourceCounts.wood, food: p.resourceCounts.food
        }));
    }
    function drive() {
        try {
            // Only the first player issues orders, on the ordinary network path.
            if (Engine.GetPlayerID() !== 1)
                return;
            const own = ownStates();
            const w = own.filter(e => e.template === workerTemplate);
            const centre = own.find(e => e.template === "structures/gaul/civil_centre");
            if (w.length !== 3 || !centre || !centre.position || !w[0].position)
                throw Error("Unexpected start roster");
            snapshot("before");
            let best, dist = Infinity;
            // Fixed test map only; ignore any entity outside current LOS.
            for (let id = 1; id <= 20000; ++id) {
                const e = Engine.GuiInterfaceCall("GetEntityState", id);
                if (!e || e.visibility !== "visible" || !e.position ||
                    !e.resourceSupply || e.resourceSupply.type.generic !== "wood" ||
                    e.resourceSupply.amount <= 0)
                    continue;
                const d = (e.position.x - w[0].position.x) ** 2 +
                          (e.position.z - w[0].position.z) ** 2;
                if (d < dist) {
                    dist = d;
                    best = e.id;
                }
            }
            if (!best)
                throw Error("No visible wood resource");
            Engine.PostNetworkCommand({ type: "gather", entities: w.map(e => e.id),
                target: best, queued: false, pushFront: false, formation: "special/formations/null" });
            Engine.PostNetworkCommand({ type: "train", entities: [centre.id],
                template: workerTemplate, count: 1, metadata: {}, pushFront: false });
            warn("IRONWOOD_CI orders submitted");
            let samples = 0;
            function sample() {
                try { snapshot("sample"); }
                catch (e) { warn("IRONWOOD_CI error " + e); }
                if (++samples < 100)
                    setTimeout(sample, 5000);
            }
            setTimeout(sample, 5000);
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
