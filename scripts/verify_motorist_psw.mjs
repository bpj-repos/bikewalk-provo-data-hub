// Executed by the private verifier from the selected PSW checkout with its own tsx.
import { readFileSync } from 'node:fs';
import { gunzipSync } from 'node:zlib';
import assert from 'node:assert/strict';
const load = async name => {
  const module = await import('./lib/' + name + '.ts');
  return module.default ?? module;
};
const { crashMapSummary } = await load('crash-map-summary');
const { findPair, matchFieldFilters } = await load('crash-field-filters');
const { severityLevels, roadUsers, parseCrashMapView } = await load('crash-map-view');
const root = process.argv[1];
const read = path => JSON.parse(gunzipSync(readFileSync(root + '/' + path)));
const map = JSON.parse(readFileSync(root + '/map.json'));
const index = read('field-index-v1/' + map.dataset + '.json.gz');
const details = read('details.json.gz');
assert.equal(index.dataset, map.dataset);
assert.equal(Object.keys(index.crashes).length, map.features.length);
const ids = new Set();
let carsOnly = 0, streets = 0, timed = 0, currentlyVisible = 0;
for (const feature of map.features) {
  const p = feature.properties;
  assert(!ids.has(p.id) && index.crashes[p.id]);
  ids.add(p.id);
  const brief = crashMapSummary(details[p.id]);
  assert.equal(brief.stateCrashId, details[p.id].records[0].recordId);
  assert.equal(brief.roadUser, 'Motorist');
  assert(severityLevels.includes(p.severity));
  if (p.roadUsers.some(user => roadUsers.includes(user))) currentlyVisible++;
  if (p.vehicleScope === 'only') carsOnly++;
  if (p.streetIds.length) streets++;
  if (p.localMinuteOfDay != null) timed++;
}
for (const level of new Set(map.features.map(f => f.properties.severity))) {
  const pair = findPair(index, 'map', 'Injury severity', level);
  assert(pair);
  const expected = new Set(map.features.filter(f => f.properties.severity === level).map(f => f.properties.id));
  assert.deepEqual(matchFieldFilters(index, [pair]), expected);
}
if (ids.size) {
  const id = ids.values().next().value;
  const view = parseCrashMapView(new URLSearchParams({dataset:map.dataset, crash:id}), 2026);
  assert.equal(view.dataset, map.dataset);
  assert.equal(view.crash, id);
}
console.log(JSON.stringify({records: ids.size, carsOnly, streets, timed, currentlyVisible}));
