#!/usr/bin/env node

import { callTool } from "../../haos-control/werkzeuge/ha-api.mjs";

const cycles = Number(process.env.ZENDURE_SOAK_CYCLES || 12);
const intervalMs = Number(process.env.ZENDURE_SOAK_INTERVAL_MS || 35_000);
const entryId = process.env.ZENDURE_ENTRY_ID;

if (!entryId) {
  throw new Error("ZENDURE_ENTRY_ID is required");
}

const hemsEntity = "binary_sensor.solarflow_800_pro2_hems_aktiv";
const socEntity = "sensor.solarflow_800_pro2_akku_ladestand";

function stateOf(result) {
  return result?.data?.state ?? result?.state;
}

async function sleep(ms) {
  await new Promise((resolve) => setTimeout(resolve, ms));
}

async function readEntity(entityId) {
  const result = await callTool("ha_get_state", { entity_id: entityId });
  return result?.data ?? result;
}

const results = [];
let heartbeatAdvanced = false;

for (let cycle = 1; cycle <= cycles; cycle += 1) {
  const before = await readEntity(hemsEntity);
  const socBefore = await readEntity(socEntity);
  const heartbeatBefore = before?.last_reported;

  if (cycle === 3 || cycle === 7 || cycle === 10) {
    await callTool("ha_set_integration", { entry_id: entryId, enabled: false });
    await sleep(2_000);
    await callTool("ha_set_integration", { entry_id: entryId, enabled: true });
  }

  await sleep(intervalMs);

  const after = await readEntity(hemsEntity);
  const socAfter = await readEntity(socEntity);
  const search = await callTool("ha_search", {
    query: "zendure",
    limit: 100,
    exact_match: true,
    include_disabled: true,
    per_domain_limit: 100,
  });
  const entities = search?.entities ?? [];
  const solarflow = entities.filter((entity) => /solarflow/i.test(entity.name || entity.friendly_name || entity.entity_id));
  const unavailable = entities.filter((entity) => entity.state === "unavailable");
  const unknown = entities.filter((entity) => entity.state === "unknown");

  const heartbeatAfter = after?.last_reported;
  if (heartbeatBefore !== heartbeatAfter) {
    heartbeatAdvanced = true;
  }

  const result = {
    cycle,
    hems: stateOf(after),
    soc: stateOf(socAfter),
    solarflowCount: solarflow.length,
    solarflowAvailable: solarflow.filter((entity) => entity.state !== "unavailable" && entity.state !== "unknown").length,
    unavailable: unavailable.length,
    unknown: unknown.length,
    heartbeatAdvanced: heartbeatBefore !== heartbeatAfter,
  };
  results.push(result);
  console.log(JSON.stringify(result));

  if (result.hems !== "on") {
    throw new Error(`HEMS heartbeat inactive in soak cycle ${cycle}`);
  }
  if (result.solarflowAvailable < 42) {
    throw new Error(`Too few SolarFlow entities available in soak cycle ${cycle}`);
  }
  if (result.unavailable > 2) {
    throw new Error(`Unexpected unavailable entities in soak cycle ${cycle}`);
  }
  if (result.unknown > 1) {
    throw new Error(`Unexpected unknown entities in soak cycle ${cycle}`);
  }
}

if (!heartbeatAdvanced) {
  throw new Error("MQTT heartbeat did not advance during the soak");
}

console.log(JSON.stringify({ success: true, cycles: results.length, heartbeatAdvanced }));
