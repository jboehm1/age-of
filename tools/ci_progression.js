// Test-only solo GUI driver. All construction and research use player commands.
(function () {
    const originalInit = init;
    const workerTemplate = "units/gaul/support_civilian";
    const prefix = "structures/gaul/";
    const stages = [
        { phase: "town", prerequisites: ["house", "storehouse"], unlock: "range" },
        { phase: "city", prerequisites: ["market", "forge"], unlock: "fortress" },
        { phase: "crown", prerequisites: ["fortress", "temple"], unlock: "wonder" }
    ];

    function state() {
        const sim = Engine.GuiInterfaceCall("GetSimulationState");
        const player = sim.players[Engine.GetPlayerID()];
        const own = Engine.GuiInterfaceCall("GetPlayerEntities").map(id =>
            Engine.GuiInterfaceCall("GetEntityState", id)).filter(Boolean);
        const workers = own.filter(entity => entity.template === workerTemplate);
        return {
            time: sim.timeElapsed,
            phase: player.phase,
            researched: Array.from(player.researchedTechs).sort(),
            stock: player.resourceCounts,
            workers: workers,
            own: own,
            centre: own.find(entity => entity.template === prefix + "civil_centre")
        };
    }

    function log(stage, current, extra = {}) {
        warn("IRONWOOD_AGE " + JSON.stringify({
            stage: stage, time: current.time, phase: current.phase,
            stock: current.stock, researched: current.researched,
            ...extra
        }));
    }

    function findBuilding(current, name) {
        return current.own.find(entity => entity.template === prefix + name && !entity.foundation);
    }

    function canResearch(tech) {
        return Engine.GuiInterfaceCall("CheckTechnologyRequirements", { tech: tech });
    }

    function canBuild(name) {
        const data = Engine.GuiInterfaceCall("GetTemplateData", { templateName: prefix + name });
        if (!data || !data.requirements)
            throw Error("No building requirement data for " + name);
        return Engine.GuiInterfaceCall("AreRequirementsMet", { requirements: data.requirements });
    }

    function findSite(position, template) {
        for (const distance of [25, 34, 43, 52, 61, 70, 79, 88, 98, 109, 120]) {
            for (let direction = 0; direction < 24; ++direction) {
                const angle = direction * Math.PI / 12;
                const x = position.x + distance * Math.cos(angle);
                const z = position.z + distance * Math.sin(angle);
                const trial = { template: template, x: x, z: z, angle: 0, actorSeed: 1 };
                const result = Engine.GuiInterfaceCall("SetBuildingPlacementPreview", trial);
                Engine.GuiInterfaceCall("SetBuildingPlacementPreview", { template: "" });
                if (result?.success)
                    return { x: x, z: z };
            }
        }
        throw Error("No valid construction site for " + template);
    }

    function construct(current, name) {
        const template = prefix + name;
        const site = findSite(current.centre.position, template);
        Engine.PostNetworkCommand({
            type: "construct", entities: current.workers.map(entity => entity.id),
            template: template, x: site.x, z: site.z, angle: 0, actorSeed: 1,
            autorepair: true, autocontinue: false, queued: false, pushFront: false,
            formation: "special/formations/null"
        });
    }

    function research(tech, building) {
        Engine.PostNetworkCommand({
            type: "research", entity: building.id, template: tech,
            metadata: {}, pushFront: false
        });
    }

    function queued(building, tech) {
        const latest = Engine.GuiInterfaceCall("GetEntityState", building.id);
        return latest.production.queue.find(item => item.technologyTemplate === tech);
    }

    function* advance(current, next) {
        const tech = "phase_" + next.phase + "_gaul";
        for (const building of next.prerequisites) {
            if (canResearch(tech))
                throw Error("Premature age permission before " + building);
            if (!findBuilding(current, building))
                construct(current, building);
            current = yield {
                description: building, timeout: 500000,
                until: value => !!findBuilding(value, building)
            };
        }
        if (!canResearch(tech) || canBuild(next.unlock))
            throw Error("Wrong pre-research requirements for " + tech);
        log("ready_" + next.phase, current, {
            tech: tech, unlock: next.unlock, beforeUnlock: false,
            prerequisites: next.prerequisites.map(building => findBuilding(current, building).id)
        });
        research(tech, current.centre);
        const centre = current.centre;
        current = yield {
            description: "queued " + tech, timeout: 6000,
            until: () => !!queued(centre, tech)
        };
        const item = queued(centre, tech);
        log("queued_" + next.phase, current, {
            tech: tech, remaining: item.timeRemaining, progress: item.progress
        });
        current = yield {
            description: "completed " + tech, timeout: 210000,
            until: value => value.phase === next.phase && value.researched.includes(tech)
        };
        if (!canBuild(next.unlock))
            throw Error("No construction unlock after " + tech);
        log("age_" + next.phase, current, { tech: tech, unlock: next.unlock, canBuild: true });
        return current;
    }

    function* play(current) {
        if (current.phase !== "village" || !current.centre || current.workers.length !== 3 ||
            current.stock.food < 3900 || current.stock.wood < 2600)
            throw Error("Unexpected rich-start scenario attributes");
        g_Selection.reset();
        g_Selection.addList([current.centre.id]);
        log("age_village", current, {
            blocked: stages.map(item => !canResearch("phase_" + item.phase + "_gaul") && !canBuild(item.unlock))
        });

        const earlyTech = "phase_town_gaul";
        const centre = current.centre;
        research(earlyTech, centre);
        const start = current.time;
        current = yield { description: "rejected premature research", timeout: 7000,
            until: value => value.time >= start + 1800 };
        if (queued(centre, earlyTech) || current.researched.includes(earlyTech))
            throw Error("Premature phase command entered the queue");
        log("early_research_rejected", current);

        for (const next of stages)
            current = yield* advance(current, next);

        const tech = "ironwood/sawyers_compact";
        const storehouse = findBuilding(current, "storehouse");
        const initialRate = current.workers[0].resourceGatherRates["wood.tree"];
        if (!canResearch(tech) || !initialRate)
            throw Error("Storehouse research or live worker rates unavailable");
        log("worker_tech_before", current, { tech: tech, rate: initialRate });
        research(tech, storehouse);
        current = yield {
            description: "completed " + tech, timeout: 57000,
            until: value => value.researched.includes(tech)
        };
        log("complete", current, {
            tech: tech, rate: current.workers[0].resourceGatherRates["wood.tree"],
            wonder: canBuild("wonder")
        });
        if (typeof ironwoodVerifyPopulationCap === "function")
            ironwoodVerifyPopulationCap();
    }

    function drive() {
        const scenario = play(state());
        let next;
        let since;
        Engine.SetSimRate(10);
        function poll() {
            try {
                const current = state();
                if (!next || next.value.until(current)) {
                    next = scenario.next(current);
                    since = current.time;
                }
                if (next.done)
                    return;
                if (current.time - since > next.value.timeout)
                    throw Error("Timed out waiting for " + next.value.description);
                setTimeout(poll, 120);
            } catch (error) {
                warn("IRONWOOD_AGE error " + error);
            }
        }
        poll();
    }

    init = function (...args) {
        const result = originalInit.apply(this, args);
        setTimeout(drive, 3000);
        return result;
    };
})();
