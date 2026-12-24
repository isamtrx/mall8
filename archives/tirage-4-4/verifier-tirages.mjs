import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { writeFileSync } from 'node:fs';

import { nextLcg32 } from './tirage-deterministe.mjs';

const SEEDS = 1_000;
const PACKETS = 16;
const PACKET_LENGTH = 8;
const ANOMALIES = ['A01', 'A02', 'A03', 'A04', 'A05', 'A06'];
const SCHEMA = 1;
const UINT32_RANGE = 2 ** 32;

const packetCandidates = Array.from({ length: 1 << PACKET_LENGTH }, (_, bits) =>
  bits.toString(2).padStart(PACKET_LENGTH, '0').replaceAll('0', 'N').replaceAll('1', 'A')
).filter(packet => packet.split('A').length === 5 && !/(NNN|AAA)/.test(packet));

function drawBounded(state, key, size) {
  const block = Math.floor(UINT32_RANGE / size);
  do {
    state[key] = nextLcg32(state[key]);
  } while (state[key] >= block * size);
  return Math.floor(state[key] / block);
}

function shuffleAnomalies(state) {
  const bag = [...ANOMALIES];
  for (let index = bag.length - 1; index > 0; index--) {
    const other = drawBounded(state, 'idRng', index + 1);
    [bag[index], bag[other]] = [bag[other], bag[index]];
  }
  return bag;
}

function fresh(seed) {
  return {
    seed, categoryRng: seed >>> 0, idRng: (seed ^ 0x9e3779b9) >>> 0,
    packet: '', packetIndex: 0, tail: '', ids: [], idIndex: 0, count: 0,
    active: null, lastVerdict: null,
  };
}

function reserve(state, destination) {
  const next = structuredClone(state);
  if (next.packetIndex === next.packet.length) {
    const available = packetCandidates.filter(packet => !/(NNN|AAA)/.test(next.tail + packet));
    assert.ok(available.length > 0, 'Chaque fin de paquet doit accepter un paquet suivant');
    next.packet = available[drawBounded(next, 'categoryRng', available.length)];
    next.packetIndex = 0;
  }
  const category = next.packet[next.packetIndex++];
  next.tail = (next.tail + category).slice(-2);
  let anomaly = null;
  if (category === 'A') {
    if (next.idIndex === next.ids.length) {
      next.ids = shuffleAnomalies(next);
      next.idIndex = 0;
    }
    anomaly = next.ids[next.idIndex++];
  }
  next.active = { visit: ++next.count, category, anomaly, destination };
  return next;
}

function decide(state, visit, verdict) {
  if (state.active?.visit !== visit) {
    return state;
  }
  const next = reserve(state, verdict === 'incorrect' ? 'reprise' : 'suite');
  next.lastVerdict = { visit, verdict };
  return next;
}

function digest(text) {
  return createHash('sha256').update(text).digest('hex');
}

function encode(state, generation) {
  const payload = JSON.stringify({ schema: SCHEMA, generation, state });
  return JSON.stringify({ payload, checksum: digest(payload) });
}

function decode(bytes) {
  try {
    const { payload, checksum } = JSON.parse(bytes);
    if (typeof payload !== 'string' || checksum !== digest(payload)) return null;
    const record = JSON.parse(payload);
    return record.schema === SCHEMA && Number.isSafeInteger(record.generation) &&
      record.generation > 0 && record.state && typeof record.state === 'object' ? record : null;
  } catch {
    return null;
  }
}

function load(slots) {
  return slots.map(decode).filter(Boolean).sort((a, b) => b.generation - a.generation)[0] ?? null;
}

function commit(slots, state, interruption = 'none') {
  const result = [...slots];
  if (interruption === 'before') return result;
  const generation = (load(slots)?.generation ?? 0) + 1;
  let bytes = encode(state, generation);
  if (interruption === 'partial') bytes = bytes.slice(0, Math.floor(bytes.length / 2));
  if (interruption === 'corrupt') {
    const record = JSON.parse(bytes);
    bytes = JSON.stringify({ ...record, payload: record.payload + ' ' });
  }
  result[(generation - 1) % 2] = bytes;
  return result;
}

function verifyDistribution(seed, checksum, totals) {
  let state = fresh(seed);
  let independent = fresh(seed);
  independent.idRng ^= 0x215a3c8d;
  const categories = [];
  const ids = [];
  for (let index = 0; index < PACKETS * PACKET_LENGTH; index++) {
    state = reserve(state, 'suite');
    independent = reserve(independent, 'suite');
    const { category, anomaly } = state.active;
    assert.equal(category, independent.active.category, 'Le sac des ID ne déplace pas les catégories');
    categories.push(category);
    if (category === 'A') ids.push(anomaly);
    else assert.equal(anomaly, null);
    if ((index + 1) % PACKET_LENGTH === 0) {
      const current = categories.slice(-PACKET_LENGTH);
      assert.equal(current.filter(value => value === 'N').length, 4);
      assert.equal(current.filter(value => value === 'A').length, 4);
      totals.packets++;
      const resumed = load(commit([null, null], state)).state;
      assert.deepEqual(resumed, state);
      assert.deepEqual(reserve(resumed, 'suite'), reserve(state, 'suite'));
      totals.packetReloads++;
    }
  }

  assert.equal(/NNN|AAA/.test(categories.join('')), false, 'Série de trois, y compris aux jonctions');
  totals.boundaries += PACKETS - 1;
  totals.normal += categories.length - ids.length;
  totals.abnormal += ids.length;
  for (let index = 0; index < ids.length; index += ANOMALIES.length) {
    const bag = ids.slice(index, index + ANOMALIES.length);
    assert.ok(bag.every(id => ANOMALIES.includes(id)));
    assert.equal(new Set(bag).size, bag.length);
    if (bag.length === ANOMALIES.length) {
      assert.deepEqual([...bag].sort(), ANOMALIES);
      totals.completeIdBags++;
    } else {
      totals.partialIdBags++;
    }
  }
  checksum.update(JSON.stringify([seed, categories, ids]));
}

function verifySaveAndFailure(seed, totals) {
  const empty = fresh(seed);
  assert.equal(empty.count, 0);
  assert.equal(empty.active, null);
  const started = reserve(empty, 'entrée');
  const current = commit([null, null], started);
  const read = load(current);
  assert.deepEqual(read.state, started);
  assert.deepEqual(load(current), read, 'Relire une visite ne change aucun état de tirage');
  totals.activeReloads++;

  const wrong = decide(read.state, read.state.active.visit, 'incorrect');
  assert.equal(wrong.count, started.count + 1);
  assert.equal(wrong.active.destination, 'reprise');
  assert.deepEqual(wrong.active, reserve(started, 'reprise').active);
  assert.deepEqual(wrong.lastVerdict, { visit: started.active.visit, verdict: 'incorrect' });
  assert.equal(decide(wrong, started.active.visit, 'incorrect'), wrong);
  totals.wrongDecisions++;

  for (const cut of ['before', 'partial', 'corrupt']) {
    assert.deepEqual(load(commit(current, wrong, cut)), read);
    totals.interruptedWrites++;
  }

  const confirmed = commit(current, wrong);
  const recovered = load(confirmed);
  assert.deepEqual(recovered, { schema: SCHEMA, generation: 2, state: wrong });
  assert.deepEqual(load(confirmed), recovered, 'La reprise conserve la destination et le tirage confirmés');
  totals.confirmedDestinations++;

  const followup = decide(recovered.state, recovered.state.active.visit, 'correct');
  const third = commit(confirmed, followup);
  assert.equal(load(third).generation, 3);
  assert.deepEqual(load(commit(confirmed, followup, 'partial')), recovered);
  totals.interruptedWrites++;
}

let rng = 0;
for (const expected of [1013904223, 1196435762, 3519870697, 2868466484, 1649599747]) {
  rng = nextLcg32(rng);
  assert.equal(rng, expected);
}
assert.equal(packetCandidates.length, 34);
for (const [tail, expected] of [['N', 29], ['NN', 17], ['A', 29], ['AA', 17]]) {
  assert.equal(packetCandidates.filter(packet => !/(NNN|AAA)/.test(tail + packet)).length, expected);
}
const totals = {
  packets: 0, boundaries: 0, normal: 0, abnormal: 0, completeIdBags: 0, partialIdBags: 0,
  packetReloads: 0, activeReloads: 0, wrongDecisions: 0, interruptedWrites: 0, confirmedDestinations: 0,
};
const fingerprint = createHash('sha256');
for (let seed = 0; seed < SEEDS; seed++) {
  try {
    verifyDistribution(seed, fingerprint, totals);
    verifySaveAndFailure(seed, totals);
  } catch (error) {
    throw new Error('Contrat invalidé pour la graine ' + seed, { cause: error });
  }
}

const result = {
  status: 'passed',
  scope: 'Référence préparatoire JavaScript. Le modèle d’écriture utilise deux chaînes en mémoire.',
  coverage: { firstSeed: 0, lastSeed: SEEDS - 1, seeds: SEEDS, packetsPerSeed: PACKETS,
    visits: totals.normal + totals.abnormal, maximumRunEnforced: 2, ...totals },
  distributionSha256: fingerprint.digest('hex'),
  unverified: ['Moteur Unreal et seuils réels', 'Écriture sur disque et arrêt du processus', 'Rendu et jouabilité'],
};
const report = JSON.stringify(result, null, 2) + '\n';
const [flag, output] = process.argv.slice(2);
if (flag !== undefined) {
  assert.equal(flag, '--output');
  assert.ok(output, 'Chemin de reçu requis');
  writeFileSync(output, report, 'utf8');
}
process.stdout.write(report);
