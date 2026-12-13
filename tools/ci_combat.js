// CI-only driver for Ironwood Combat Trials. Uses ordinary player orders.
(function () {
    const originalInit = init;
    const formation = "special/formations/null";
    const guard = "units/gaul/infantry_swordsman_b";
    const spear = "units/gaul/infantry_spearman_b";
    const unit = id => Engine.GuiInterfaceCall("GetEntityState", id);
    const sim = () => Engine.GuiInterfaceCall("GetSimulationState");
    const stocks = () => sim().players[1].resourceCounts;
    const visibleEntities = () => Engine.GuiInterfaceCall("GetNonGaiaEntities")
        .map(unit).filter(state => state && state.visibility === "visible");

    function report(stage, values = {}) {
        warn("IRONWOOD_COMBAT " + JSON.stringify({stage, time: sim().timeElapsed, ...values}));
    }

    function fail(error) {
        report("error", {message: String(error)});
    }

    function drive() {
        try {
            if (Engine.GetPlayerID() !== 1)
                throw Error("Combat fixture needs local player 1");
            const states = visibleEntities();
            const find = (player, template, lane) => {
                const state = states.find(entity => entity.player === player && entity.template === template &&
                    (!lane || Math.abs(entity.position.z - lane * 4) < 4));
                if (!state)
                    throw Error("Combat fixture entity missing: " + template);
                return state;
            };
            const barracks = find(1, "structures/gaul/barracks");
            const rivals = [
                {
                    stage: "spear_cavalry",
                    attacker: find(1, spear, 55),
                    target: find(2, "units/gaul/cavalry_swordsman_b", 55)
                },
                {
                    stage: "spear_infantry",
                    attacker: find(1, spear, 105),
                    target: find(2, guard, 105)
                },
                {
                    stage: "archer",
                    attacker: find(1, "units/gaul/infantry_archer_b", 155),
                    target: find(2, spear, 155)
                }
            ];

            const startResources = stocks();
            const startTime = sim().timeElapsed;
            let costObserved = false;
            let guardObserved = false;
            let activeRival = 0;
            report("before", {food: startResources.food, metal: startResources.metal, barracks: barracks.id});
            Engine.PostNetworkCommand({type: "train", entities: [barracks.id], template: guard,
                count: 1, metadata: {}, pushFront: false});

            function issueAttack(rival) {
                Engine.CameraMoveTo((rival.target.position.x + rival.attacker.position.x) / 2,
                    rival.target.position.z);
                rival.orderedAt = sim().timeElapsed;
                Engine.PostNetworkCommand({type: "attack", entities: [rival.attacker.id],
                    target: rival.target.id, formation, allowCapture: false, queued: false, pushFront: false});
                report("attack_order", {lane: rival.stage, attacker: rival.attacker.id, target: rival.target.id});
            }
            issueAttack(rivals[activeRival]);

            function sample() {
                try {
                    const now = sim().timeElapsed;
                    if (now - startTime > 65000)
                        throw Error("Timed out waiting for combat and training");
                    const resources = stocks();
                    if (!costObserved && (resources.food !== startResources.food || resources.metal !== startResources.metal)) {
                        costObserved = true;
                        report("guard_paid", {food: resources.food, metal: resources.metal});
                    }
                    if (!guardObserved) {
                        const trained = visibleEntities().find(entity => entity.player === 1 && entity.template === guard);
                        if (trained) {
                            guardObserved = true;
                            report("guard_trained", {id: trained.id, hp: trained.hitpoints});
                        }
                    }
                    if (activeRival < rivals.length) {
                        const rival = rivals[activeRival];
                        const target = unit(rival.target.id);
                        if (!target || target.visibility !== "visible")
                            throw Error("Target disappeared before recording its first hit: " + rival.stage);
                        if (target.hitpoints < rival.target.hitpoints) {
                            const damage = rival.target.hitpoints - target.hitpoints;
                            Engine.CameraMoveTo(target.position.x, target.position.z);
                            report(rival.stage, {attacker: rival.attacker.id, target: target.id,
                                hp_before: rival.target.hitpoints, hp_after: target.hitpoints, damage,
                                elapsed_ms: now - rival.orderedAt});
                            ++activeRival;
                            if (activeRival < rivals.length) {
                                // Let the screenshot workflow capture the current lane before moving the camera.
                                setTimeout(() => {
                                    try {
                                        issueAttack(rivals[activeRival]);
                                        sample();
                                    } catch (error) {
                                        fail(error);
                                    }
                                }, 1700);
                                return;
                            }
                        }
                    }
                    if (activeRival < rivals.length || !guardObserved)
                        setTimeout(sample, 80);
                    else
                        report("complete");
                } catch (error) {
                    fail(error);
                }
            }

            setTimeout(sample, 80);
        } catch (error) {
            fail(error);
        }
    }

    init = function (...args) {
        const result = originalInit.apply(this, args);
        setTimeout(drive, 1000);
        return result;
    };
})();
