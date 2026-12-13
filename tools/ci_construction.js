// CI-only driver for player 2. Issues ordinary commands from the real GUI session.
(function () {
    const originalInit = init;
    const houseTemplate = "structures/gaul/house";
    const workerTemplate = "units/gaul/support_civilian";
    const centreTemplate = "structures/gaul/civil_centre";
    const formation = "special/formations/null";

    function entityState(id) {
        return Engine.GuiInterfaceCall("GetEntityState", id);
    }

    function state() {
        const sim = Engine.GuiInterfaceCall("GetSimulationState");
        const player = sim.players[Engine.GetPlayerID()];
        const own = Engine.GuiInterfaceCall("GetPlayerEntities").map(entityState).filter(Boolean);
        const centre = own.find(entity => entity.template === centreTemplate);
        const workers = own.filter(entity => entity.template === workerTemplate).map(entity => entity.id);
        const houses = own.filter(entity => entity.template === houseTemplate ||
            entity.template === "foundation|" + houseTemplate);
        return {
            time: sim.timeElapsed,
            centre: centre,
            workers: workers,
            houses: houses,
            queue: centre?.production?.queue || [],
            pop: player.popCount,
            limit: player.popLimit,
            wood: player.resourceCounts.wood,
            food: player.resourceCounts.food
        };
    }

    function record(stage, current, extra = {}) {
        warn("IRONWOOD_CONSTRUCTION " + JSON.stringify({
            stage: stage,
            time: current.time,
            workers: current.workers.length,
            houses: current.houses.map(house => ({
                id: house.id, hp: house.hitpoints, maxHp: house.maxHitpoints,
                foundation: !!house.foundation, builders: house.foundation?.numBuilders || 0
            })),
            queue: current.queue.map(item => ({
                id: item.id, template: item.unitTemplate, count: item.count,
                progress: item.progress, remaining: item.timeRemaining
            })),
            pop: current.pop,
            limit: current.limit,
            wood: current.wood,
            food: current.food,
            ...extra
        }));
    }

    function placement(position, template = houseTemplate) {
        return Engine.GuiInterfaceCall("SetBuildingPlacementPreview", {
            template: template, x: position.x, z: position.z, angle: 0, actorSeed: 1
        });
    }

    function findSite(position) {
        for (const distance of [21, 28, 35, 42]) {
            for (let direction = 0; direction < 12; ++direction) {
                const angle = direction * Math.PI / 6;
                const site = {
                    x: position.x + distance * Math.cos(angle),
                    z: position.z + distance * Math.sin(angle)
                };
                const result = placement(site);
                placement(site, "");
                if (result.success)
                    return site;
            }
        }
        throw Error("No legal house site near the civic centre");
    }

    function construct(position, workers) {
        Engine.PostNetworkCommand({
            type: "construct", entities: workers,
            template: houseTemplate, x: position.x, z: position.z, angle: 0, actorSeed: 1,
            autorepair: false, autocontinue: false, queued: false, pushFront: false, formation: formation
        });
    }

    function repair(target, workers) {
        Engine.PostNetworkCommand({
            type: "repair", target: target, entities: workers, autocontinue: false,
            queued: false, pushFront: false, formation: formation
        });
    }

    function train(centre) {
        Engine.PostNetworkCommand({
            type: "train", template: workerTemplate, entities: [centre.id],
            count: 1, metadata: {}, pushFront: false
        });
    }

    function cancel(centre, id) {
        Engine.PostNetworkCommand({ type: "stop-production", entity: centre.id, id: id });
    }

    function drive() {
        if (Engine.GetPlayerID() !== 2)
            return;

        let before, site, stoppedHp, runningId, waitingId;
        let step = 0;
        let since = 0;
        let started = false;
        const stages = [
            ["collision_rejected", (_, elapsed) => elapsed >= 2000, current => {
                record("collision_rejected", current);
                if (current.houses.length || current.wood !== before.wood)
                    throw Error("Overlapping house unexpectedly consumed wood or created a foundation");
                site = findSite(current.centre.position);
                construct(site, [current.workers[0]]);
            }],
            ["foundation_paid", current => current.houses[0]?.foundation, current => {
                record("foundation_paid", current);
                Engine.PostNetworkCommand({ type: "delete-entities", entities: [current.houses[0].id] });
            }],
            ["foundation_cancelled", current => !current.houses.length, current => {
                record("foundation_cancelled", current);
                site = findSite(current.centre.position);
                construct(site, [current.workers[0]]);
            }],
            ["foundation_recreated", current => current.houses[0]?.foundation, current => {
                record("foundation_recreated", current);
                repair(current.houses[0].id, [current.workers[0]]);
            }],
            ["single_builder", current => current.houses[0]?.foundation?.numBuilders === 1 && current.houses[0].hitpoints > 1, current => {
                record("single_builder", current);
                Engine.PostNetworkCommand({ type: "stop", entities: [current.workers[0]] });
            }],
            ["builder_stopped", current => current.houses[0]?.foundation?.numBuilders === 0, current => {
                stoppedHp = current.houses[0].hitpoints;
                record("builder_stopped", current);
            }],
            ["foundation_paused", (_, elapsed) => elapsed >= 2600, current => {
                record("foundation_paused", current);
                if (current.houses[0]?.hitpoints !== stoppedHp)
                    throw Error("Foundation progressed while builder was stopped");
                repair(current.houses[0].id, current.workers);
            }],
            ["multiple_builders", current => current.houses[0]?.foundation?.numBuilders >= 2, current => {
                record("multiple_builders", current);
            }],
            ["house_finished", current => current.houses[0] && !current.houses[0].foundation, current => {
                record("house_finished", current);
                train(current.centre);
                train(current.centre);
            }],
            ["queue_ordered", current => current.queue.length === 2 && current.queue[0].progress > 0, current => {
                [runningId, waitingId] = current.queue.map(item => item.id);
                record("queue_ordered", current);
                cancel(current.centre, waitingId);
            }],
            ["waiting_item_cancelled", current => current.queue.length === 1 && current.queue[0].id === runningId, current => {
                record("waiting_item_cancelled", current);
                train(current.centre);
            }],
            ["queue_refilled", current => current.queue.length === 2, current => {
                waitingId = current.queue[1].id;
                record("queue_refilled", current);
            }],
            ["queue_advanced", current => current.workers.length === before.workers.length + 1 &&
                current.queue.length === 1 && current.queue[0].id === waitingId && current.queue[0].progress > 0, current => {
                record("queue_advanced", current);
                cancel(current.centre, waitingId);
            }],
            ["complete", current => !current.queue.length, current => {
                record("complete", current);
            }]
        ];

        function next() {
            try {
                const current = state();
                if (!started) {
                    if (!current.centre || current.workers.length !== 3)
                        throw Error("Unexpected guest opening roster");
                    before = current;
                    const blocked = placement(current.centre.position);
                    placement(current.centre.position, "");
                    record("before", current, { collisionPreviewRejected: !blocked.success });
                    construct(current.centre.position, [current.workers[0]]);
                    started = true;
                    since = current.time;
                } else {
                    const [label, ready, action] = stages[step];
                    if (ready(current, current.time - since)) {
                        action(current);
                        ++step;
                        since = current.time;
                    } else if (current.time - since >= 70000) {
                        record("stalled", current, { expected: label });
                        throw Error("Timed out waiting for " + label);
                    }
                }
                if (step < stages.length)
                    setTimeout(next, 1000);
            } catch (error) {
                warn("IRONWOOD_CONSTRUCTION error " + error);
            }
        }
        next();
    }

    init = function (...args) {
        const result = originalInit.apply(this, args);
        setTimeout(drive, 10000);
        return result;
    };
})();
