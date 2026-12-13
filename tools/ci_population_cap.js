// CI-only continuation of the solo rich-start progression match.
// This uses a normal batch command to exercise the actual population-limit path.
function ironwoodVerifyPopulationCap() {
    const workerTemplate = "units/gaul/support_civilian";
    const playerId = Engine.GetPlayerID();
    const state = () => {
        const sim = Engine.GuiInterfaceCall("GetSimulationState");
        const player = sim.players[playerId];
        const own = Engine.GuiInterfaceCall("GetPlayerEntities").map(id =>
            Engine.GuiInterfaceCall("GetEntityState", id)).filter(Boolean);
        const centre = own.find(entity => entity.template === "structures/gaul/civil_centre");
        return {
            time: sim.timeElapsed,
            centre: centre?.id,
            queue: centre?.production?.queue || [],
            count: player.popCount,
            limit: player.popLimit,
            workers: own.filter(entity => entity.template === workerTemplate).length,
            food: player.resourceCounts.food,
            blocked: player.trainingBlocked
        };
    };
    const train = (current, count) => Engine.PostNetworkCommand({
        type: "train", template: workerTemplate, entities: [current.centre],
        count: count, metadata: {}, pushFront: false
    });
    const cancel = current => Engine.PostNetworkCommand({
        type: "stop-production", entity: current.centre, id: current.queue[0].id
    });
    const record = (stage, current) => warn("IRONWOOD_CAP " + JSON.stringify({ stage: stage, ...current }));

    const before = state();
    const seats = before.limit - before.count;
    if (!before.centre || before.queue.length || seats < 1 || before.food < (seats + 1) * 50) {
        record("invalid_start", before);
        return;
    }

    const stages = [
        ["overflow_blocked", (current, elapsed) => current.blocked && elapsed >= 5000, cancel],
        ["overflow_cancelled", current => !current.blocked && !current.queue.length, current => train(current, seats)],
        ["cap_reserved", current => current.count === current.limit && current.queue[0]?.progress > 0, cancel],
        ["complete", current => !current.queue.length && current.count === before.count, () => {}]
    ];
    let index = 0;
    let since = before.time;
    function next() {
        const current = state();
        const elapsed = current.time - since;
        const [label, ready, action] = stages[index];
        if (ready(current, elapsed)) {
            record(label, current);
            action(current);
            since = current.time;
            ++index;
        } else if (elapsed >= 18000) {
            record("timed_out", current);
            return;
        }
        if (index < stages.length)
            setTimeout(next, 1000);
    }
    record("before", before);
    train(before, seats + 1);
    setTimeout(next, 1000);
}
