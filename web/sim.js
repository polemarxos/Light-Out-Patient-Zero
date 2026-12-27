// Rules of the outbreak. No drawing here, so the balance bot can run it without a browser.
const C = MAP.c, NC = C.length, IX = Object.fromEntries(C.map((c, i) => [c.i, i]));
C.forEach(c => { c.nb = c.b.map(k => IX[k]); c.traffic = Math.pow(c.p, .5) * (c.w === 2 ? 3 : c.w === 1 ? 1.6 : 1); c.airp = c.p > 3e6 || c.w === 2 || (c.s && !c.b.length); c.brain = Math.pow(c.p, .45) * [.5, 1.3, 3][c.w]; c.cl = c.t < 7 ? 'cold' : c.t > 22 ? 'hot' : 'mild'; });
const WORLD = C.reduce((s, c) => s + c.p, 0), BRAINS = C.reduce((s, c) => s + c.brain, 0);
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, rnd = Math.random;
const pickW = (n, w) => { const a = []; let s = 0; for (let i = 0; i < n; i++) s += a[i] = w(i); if (s <= 0) return -1; let r = rnd() * s; for (let i = 0; i < n; i++) if ((r -= a[i]) <= 0 && a[i] > 0) return i; return -1; };
const MILE = [2e4, 3e6, 8e7, 6e8, 2e9, 4e9];
const climate = (S, i) => S.scen === 'ice' || S.freeze > S.day ? 'cold' : S.scen === 'hot' ? 'hot' : C[i].cl;
const histOf = S => typeof HIST !== 'undefined' ? HIST[S.scen] : null;
const dryOf = (S, i) => S.scen === 'hot' ? 1 : C[i].a, wealth = (S, i) => S.scen === 'gold' ? 2 : histOf(S) && !histOf(S).air ? Math.min(1, C[i].w) : C[i].w;
const has = (S, id) => S.cards.includes(id);

// latitude from the map, and the season there on a given day (Jan 15 is mid winter in the north)
C.forEach(c => { const y = (c.y + 30) / 987; c.lat = ((((-198.2495 * y + 570.9429) * y - 628.3971) * y + 328.2421) * y - 223.0107) * y + 90.0298; c.tilt = Math.abs(c.lat) < 12 ? 0 : Math.sign(c.lat) * Math.min(1, Math.abs(c.lat) / 40); });
const cold = (S, i) => Math.cos((S.day - 14) / 365 * 2 * Math.PI) * C[i].tilt;
const zeroOf = S => ZERO.find(z => z.id === S.zero);
const perk = (S, id) => !!S.perks && S.perks.includes(id);
const clampD = (v, a, b) => Math.min(b, Math.max(a, v));
function newGame(type, diff, name, scen = 'std', zero = null, perks = []) {
  // det: how far the doctors are from finding the disease, 0 to 1. limit: how much evidence they need this time, drawn at random
  const S = { v: 5, type, diff, name, scen, zero, perks, det: 0, limit: Math.max(.1, -Math.log(1 - rnd())), why: [0, 0, 0], rate: 0, alert: 0, swap: perks.includes('reass') ? 1 : 0, day: 0, start: -1, dna: 6, has: {}, cards: [], offer: null, mile: 0, bought: 0, cure: 0, seen: 0, alarm: 0, labs: [], labDay: 0, broke: 0, over: null, score: 0, tI: 0, tD: 0, tR: 0,
    I: C.map(() => 0), D: C.map(() => 0), R: C.map(() => 0), hit: C.map(() => 0), al: C.map(() => 0), fell: C.map(() => 0), react: C.map(() => 0), col: C.map(() => 0), colDay: C.map(() => 0),
    air: C.map(c => c.airp ? 1 : -1), sea: C.map(c => c.s ? 1 : -1), land: C.map(c => c.nb.length ? 1 : -1), stance: C.map(() => .75 + rnd() * .6), trips: [], orbs: [], combos: [], hist: [], ev: [], oid: 1, paid: 0, owe: 0, lastNew: -1, nCountries: 0,
    pw: 0, uses: 0, awake: STRAINS[type].pw.once ? 0 : 1, freeze: 0, hold: 0, reopen: 0 };
  const H = histOf(S); if (H && !H.air) S.air = S.air.map(() => -1);
  if (scen === 'shut') S.air = S.air.map(v => v === 1 ? 0 : v); if (scen === 'wait') S.seen = S.det = 1; if (scen === 'move') S.stance = S.stance.map(v => v * .72);
  if (zero === 'sold') { S.dna = 3; S.stance = S.stance.map(v => v * 1.22); }
  if (perk(S, 'lyso')) { const o = Object.values(STRAINS[type].nodes).filter(n => !n.prev && !n.sym); S.has[o[Math.floor(rnd() * o.length)].id] = 1; }
  return S;
}
function stats(S) {
  const key = S.bought + '|' + S.cards.length + '|' + S.awake; if (S.st && S.st.k === key) return S.st;
  const G = STRAINS[S.type], s = { k: key, inf: 2, sev: 0, let: 0, air: 1, sea: 1, land: 1, slow: 0, cold: 0, hot: 0, dry: 0, wet: 0, rich: 0, poor: 0, mut: G.mut, hide: 1, reinf: 0, relapse: 0, feed: 0, net: 0, famine: 0, hatch: 0, ctrl: 0, sab: 0, corpse: 0 };
  for (const id in S.has) { const n = G.nodes[id]; s.inf += n.inf; s.sev += n.sev; s.let += n.let; for (const f in n.fx) if (f === 'hide') s.hide *= n.fx.hide; else if (f in s) s[f] += n.fx[f]; }
  for (const c of G.c) if (c.need.every(k => S.has[k])) { s.inf += c.inf; s.let += c.let; if (!S.combos.includes(c.id)) { S.combos.push(c.id); S.ev.push({ k: 'combo', c }); } }
  s.mul = G.inf; if (has(S, 'over')) s.mul *= 1.15; if (has(S, 'rush')) s.mul *= 1.35;
  if (has(S, 'night')) s.air *= 2; if (has(S, 'stow')) s.sea *= 3; if (G.trip) { s.air *= G.trip; s.sea *= G.trip; } const H = histOf(S); if (H) { s.sea *= H.sea; s.wet += H.wet || 0; if (!H.air) s.land *= 1.25; }
  if (has(S, 'quiet')) s.hide *= .7; if (has(S, 'dark')) { s.let *= 1.45; s.sev *= 1.2; }
  const Z = zeroOf(S); s.riot = 1; let seen = 1; if (Z) for (const f in Z.fx) { const v = Z.fx[f]; if (f === 'hide') s.hide *= v; else if (f === 'show') seen = v; else if (f === 'mul') s.mul *= v; else if (['air', 'sea', 'land'].includes(f)) s[f] *= v; else if (f === 'riot') s.riot = v; else s[f] += v; }
  // perks: plain multipliers, plus the ones that depend on the country (z)
  Object.assign(s, { res: 1, det: 1, early: 1, letRich: 1, letPoor: 1, letLate: 1, end: 1, heal: 1, clim: 0, hosp: 0, dna: 1, orb: 1, hotRes: 1, z: null }); let leak = 0;
  for (const id of S.perks || []) { const fx = PERK[id]?.fx; for (const f in fx) { const v = fx[f]; if (f === 'z') { s.z ||= {}; for (const k in v) s.z[k] = (s.z[k] || 1) * v[k]; } else if (f === 'inf') s.mul *= v; else if (f === 'leak') leak += v; else if (['reinf', 'relapse', 'mut', 'clim', 'hosp'].includes(f)) s[f] += v; else s[f] *= v; } }
  s.rawSev = s.sev; s.rawLet = s.let; if (!S.awake) { s.sev = 0; s.let = 0; }
  s.slowMul = (1 - Math.min(.62, s.slow)) * (has(S, 'fake') ? .82 : 1) * Math.pow(G.cure || 1, S.diff === 2 || S.scen === 'wait' ? .55 : 1) * (H ? H.cure : 1) * (S.scen === 'wait' ? .7 : 1) * s.res; s.leak = (has(S, 'smug') ? .3 : 0) + leak; s.ice = has(S, 'ice') ? 1.5 : 1; s.fire = has(S, 'fire') ? 1.35 : 1; s.show = s.sev * s.hide * seen;
  return S.st = s;
}
const costOf = (S, n) => Math.max(1, Math.round((n.cost * 1.2 + S.bought * .6) * (has(S, 'cheap') ? .85 : 1)));
// AEGIS labs. Each has one job: what it does while it works, and what happens when its bar is full (then it starts again)
const LABS = {
  vac: { ic: 'syr', c: '#2fd0ac', res: .18, days: 110, n: 'Εμβόλιο|Vaccine', d: 'Θεραπεία 18% πιο γρήγορη.|Cure 18% faster.', e: 'θεραπεία +4%|cure +4%' },
  drug: { ic: 'pill', c: '#ff8fb0', res: .08, days: 95, n: 'Φάρμακα|Medicines', d: 'Λιγότεροι θάνατοι σε όλο τον κόσμο: −10%.|Fewer deaths all over the world: −10%.', e: 'για 30 μέρες σχεδόν οι μισοί θάνατοι|for 30 days almost half the deaths' },
  trace: { ic: 'eye', c: '#ffc14d', res: .08, days: 70, n: 'Ιχνηλάτηση|Contact tracing', d: 'Εδώ και στους γείτονες απλώνεσαι 25% πιο αργά.|Here and next door you spread 25% slower.', e: 'οι γείτονες κλείνουν τα σύνορα|the neighbours close their borders' },
  guard: { ic: 'lock', c: '#7db8ff', res: .08, days: 80, n: 'Φύλαξη συνόρων|Border control', d: 'Ετοιμάζει ελέγχους στα μεγάλα αεροδρόμια και λιμάνια.|It prepares checks at the big airports and ports.', e: 'τρεις χώρες κλείνουν αεροδρόμια και λιμάνια|three countries close airports and ports' } };
const LEAK = 18; // days that a quiet leak needs
const labOf = (S, i) => (S.lab ||= {})[i] ||= { k: 'vac', p: 0, leak: 0 }; // games of older versions have labs without a job
const leakCost = S => Math.max(1, Math.round(labCost(S) * .6));
function openLab(S, i) { const n = {}; for (const j of S.labs) n[labOf(S, j).k] = (n[labOf(S, j).k] || 0) + 1; const K = Object.keys(LABS), k = K[pickW(K.length, q => (q ? 1 : 1.3) / (1 + 3 * (n[K[q]] || 0)))]; S.labs.push(i); (S.lab ||= {})[i] = { k, p: 0, leak: 0 }; S.ev.push({ k: 'lab', i, w: k }); }
function leakLab(S, i) { const L = labOf(S, i); if (!S.labs.includes(i) || L.leak || S.dna < leakCost(S) || S.I[i] < 1) return false; S.dna -= leakCost(S); S.broke++; L.leak = 1; return true; }
function labDone(S, i, k) {
  if (k === 'vac') S.cure = Math.min(99, S.cure + 4); else if (k === 'drug') S.relief = S.day + 30;
  else if (k === 'trace') { for (const j of [i, ...C[i].nb]) if (S.land[j] === 1 && S.col[j] !== 2 && !S.fell[j]) shut(S, j, 'land'); }
  else for (const j of C.map((c, j) => j).filter(j => S.air[j] === 1 && !S.fell[j] && S.col[j] !== 2).sort((a, b) => C[b].traffic - C[a].traffic).slice(0, 3)) for (const g of ['air', 'sea']) if (S[g][j] === 1) shut(S, j, g);
  S.ev.push({ k: 'labdone', i, w: k });
}
function workLabs(S) { for (const i of S.labs.slice()) { const L = labOf(S, i); if (L.leak) { if (S.I[i] < 1) L.leak = 0; else if (++L.leak > LEAK) { dropLab(S, i, 1); S.ev.push({ k: 'leak', i }); continue; } } if (S.cure >= 100) continue; L.p += (1 - .7 * S.I[i] / C[i].p) / LABS[L.k].days; if (L.p >= 1) { L.p = 0; labDone(S, i, L.k); } } }
const labCost = S => Math.max(2, Math.round((7 + S.broke * 2) * (has(S, 'mole') ? .5 : 1)));
const canBuy = (S, n) => !S.has[n.id] && (!n.prev || S.has[n.prev]) && S.dna >= costOf(S, n);
const formOf = S => { const n = Object.keys(S.has).length; return n < 6 ? 1 : n < 12 ? 2 : 3; };

const PAY = { reach: 140, people: 60, lands: 75, dead: 25 };
const earned = (S, touched, dead) => PAY.reach * Math.max(0, Math.log10(Math.max(1, touched * WORLD))) / Math.log10(WORLD) + PAY.people * touched + PAY.lands * S.nCountries / NC + PAY.dead * dead;
function infect(S, i, amount, from) {
  const free = C[i].p - S.I[i] - S.D[i] - S.R[i]; if (S.over || free < 1) return false;
  const fresh = !S.hit[i]; S.I[i] += Math.min(amount, free);
  if (fresh) { S.hit[i] = S.day || 1; S.nCountries++; if (S.day > 0) { S.lastNew = i; S.ev.push({ k: 'new', i }); } }
  return fresh;
}
function orb(S, i, k, v) { if (S.orbs.length < 14) S.orbs.push({ id: S.oid++, i, k, v, t: 0 }); }
function burst(S, n) { for (; n > 0; n--) { const i = pickW(NC, i => S.hit[i] ? 0 : Math.sqrt(C[i].p)); if (i >= 0) infect(S, i, 20); } }
function gain(S, n) { S.has[n.id] = 1; S.bought++; if (n.fx.back) S.cure = Math.max(0, S.cure - n.fx.back); if (n.fx.burst) burst(S, n.fx.burst); stats(S); }
function buy(S, id) { const n = STRAINS[S.type].nodes[id]; if (!canBuy(S, n)) return false; S.dna -= costOf(S, n); gain(S, n); return true; }
function canDrop(S, n) { return n.sym && S.has[n.id] && !(n.next && S.has[n.next]) && S.dna >= 2; }
function drop(S, id) { const n = STRAINS[S.type].nodes[id]; if (!canDrop(S, n)) return false; S.dna -= 2; delete S.has[id]; S.bought++; stats(S); return true; }
function pop(S, id) {
  const k = S.orbs.findIndex(o => o.id === id); if (k < 0) return null; const o = S.orbs.splice(k, 1)[0];
  if (o.k === 'dna') { o.got = o.v; S.dna += o.got; } else { S.cure = Math.max(0, S.cure - 1.3 * stats(S).orb); o.got = 0; }
  return o;
}
function breakLab(S, i) { if (S.dna < labCost(S) || S.I[i] < 1 || !S.labs.includes(i)) return false; S.dna -= labCost(S); S.broke++; dropLab(S, i); return true; }
function dropLab(S, i, n = 3) { S.labs = S.labs.filter(x => x !== i); if (S.lab) delete S.lab[i]; S.cure = Math.max(0, S.cure - n); S.labDay = S.day; }
function takeCard(S, id) {
  S.cards.push(id); S.offer = null; stats(S);
  if (id === 'loot') S.dna += 12; if (id === 'wave') burst(S, 7); if (id === 'rush') S.cure = Math.min(99, S.cure + 10); if (id === 'mole') { S.labs = []; S.lab = {}; }
  if (id === 'riot') for (let i = 0; i < NC; i++) if (rnd() < .5) { openUp(S, i); S.stance[i] *= 1.35; }
}
// no crews, no passengers: airports and ports of a silent country stay shut. Only its land border has nobody to guard it
function ground(S, i) { for (const k of ['air', 'sea']) if (S[k][i] === 1) S[k][i] = 0; if (S.land[i] === 0) S.land[i] = 1; }
function openUp(S, i, G = ['air', 'sea', 'land']) { for (const k of G) if (S[k][i] === 0) S[k][i] = 1; }

/* the strain's own power; charge runs from 0 to 1 */
const powerCd = S => STRAINS[S.type].pw.cd * (has(S, 'charge') ? .6 : 1) * (S.type === 'virus' ? 1 + .6 * S.uses : 1);
const powerReady = S => S.start >= 0 && !S.over && S.pw >= 1 && !(STRAINS[S.type].pw.once && S.awake);
function power(S, i = -1) {
  if (!powerReady(S) || (STRAINS[S.type].pw.aim && i < 0)) return false; const k = S.type; S.pw = 0; S.uses++; S.told = 0;
  if (k === 'virus') { S.cure = Math.max(0, S.cure - 14 / (1 + .3 * (S.uses - 1))); for (let j = 0; j < NC; j++) { const q = S.R[j] * .7; S.R[j] -= q; S.I[j] += q * .1; } }
  if (k === 'bact') S.hold = S.day + 35;
  if (k === 'fung') { infect(S, i, 2000); for (const j of C[i].nb) if (rnd() < .4) infect(S, j, 200); }
  if (k === 'para') { openUp(S, i); S.stance[i] = 9; S.al[i] *= .3; infect(S, i, 1000); }
  if (k === 'prion') S.awake = 1;
  if (k === 'ice') S.freeze = S.day + 50;
  stats(S); S.ev.push({ k: 'power', i }); return true;
}
function beta(S, i, s) {
  const c = C[i], cl = climate(S, i), w = wealth(S, i); let m = 1;
  if (cl === 'cold') m *= Math.min(1.15, (S.scen === 'ice' ? .4 : .3) + s.cold + (S.type === 'ice' ? .5 : 0)) * s.ice; if (cl === 'hot') m *= Math.min(1.4, .55 + s.hot - (S.type === 'ice' ? .25 : 0)) * s.fire;
  if (dryOf(S, i)) m *= Math.min(1.15, .7 + s.dry); else m *= 1 + s.wet * (cl === 'hot' ? 1 : .5);
  if (s.clim && m < 1) m = 1 - (1 - m) * (1 - s.clim);
  if (w === 2) m *= Math.min(1.05, .42 + s.rich); else if (w === 1) m *= Math.min(1.05, .8 + s.rich * .4); else m *= 1.05 + s.poor;
  m *= 1 + SEASON[S.type] * cold(S, i);
  if (s.z) { const z = s.z, k = cold(S, i), on = [cl, dryOf(S, i) ? 'dry' : 'wet', ['poor', 'mid', 'rich'][w], k > .3 && 'winter', k < -.3 && 'summer', S.col && S.col[i] === 2 && 'riot', c.p > 5e7 && 'big', cl === 'hot' && w === 0 && 'hotpoor']; for (const q of on) if (q && z[q]) m *= z[q]; }
  if (s.slowed?.has(i)) m *= .75; if (S.labs.includes(i)) m *= .80; const co = S.col ? S.col[i] : 0; if (co === 2) m *= 1.08; else if (co === 3) m *= .85; const re = co === 2 || co === 4 ? 0 : S.react[i]; if (re === 1) m *= .72; else if (re === 2 && !S.has.mask) m *= .84; else if (re === 3) m *= 1.06; else if (re === 4) m *= .92; if (s.feed) m *= 1 + s.feed * S.cure / 100;
  if (s.net && c.nb.length) { let q = 0; for (const j of c.nb) q += (S.I[j] + S.D[j]) / C[j].p; m *= 1 + s.net * Math.min(1, q / Math.min(3, c.nb.length)); }
  return (.034 + s.inf * .0068) * s.mul * m * (1 - .35 * S.al[i]);
}
// Order breaks down in four steps: 1 hospitals full, 2 riots, 3 army, 4 silence
const RICHER = [1.3, 1, .7];
function collapse(S, i, s, fr, dd) {
  const k = S.col[i], ago = S.day - S.colDay[i]; let up = 0;
  if (S.fell[i] || dd > .65) up = k < 4 ? 4 : 0;
  else if (S.awake && S.cure < 100) {
    const p = RICHER[wealth(S, i)] * s.riot, ill = fr * Math.min(1, s.sev / 18 + s.let / 14);
    if (k === 0) up = (ill > (s.hosp ? .06 : .12) || dd > (s.hosp ? .01 : .02)) && rnd() < (s.hosp ? .12 : .06) * p ? 1 : 0;
    else if (k === 1) up = ago > 12 && (dd > .06 || ill > .5) && rnd() < .05 * p ? 2 : 0;
    else if (k === 2) up = ago > 12 && dd > .16 && rnd() < .06 ? 3 : 0;
  }
  if (!up) return; S.col[i] = up; S.colDay[i] = S.day; S.ev.push({ k: 'col', i, n: up });
  if (up === 2) openUp(S, i, ['land']); // the crowd walks through the barriers
  if (up === 3) for (const g of ['air', 'sea', 'land']) if (S[g][i] === 1) S[g][i] = 0;
  if (up === 4) ground(S, i);
}
function step(S) {
  if (S.over || S.offer || S.start < 0) return; S.col ||= C.map(() => 0); S.colDay ||= C.map(() => 0);
  S.day++; const s = stats(S), df = DIFF[S.diff], G = STRAINS[S.type]; let I = 0, D = 0, R = 0, research = 0, worry = 0; const dread = .34 * Math.sqrt((S.tI + S.tD) / WORLD), hatch = s.hatch && S.day % 45 === 0, wait = S.scen === 'wait' ? .05 : 0;
  if (S.pw < 1) S.pw = Math.min(1, S.pw + 1 / powerCd(S)); if (S.pw >= 1 && !S.told && !G.pw.once) { S.told = 1; S.ev.push({ k: 'ready' }); }
  if (hatch) S.ev.push({ k: 'hatch' });
  if (S.day === 1 && perk(S, 'market')) infect(S, S.start, 9); if ((S.day === 20 && perk(S, 'spill')) || (S.day % 60 === 0 && perk(S, 'malaria'))) burst(S, 1);
  s.slowed = null; let drugs = 0; for (const i of S.labs) { const k = labOf(S, i).k; if (k === 'trace') { s.slowed ||= new Set(); s.slowed.add(i); C[i].nb.forEach(j => s.slowed.add(j)); } if (k === 'drug') drugs++; }
  const late = ((S.tI + S.tD) / WORLD > .5 ? s.letLate : 1) * Math.max(.7, 1 - .1 * drugs) * (S.relief > S.day ? .6 : 1);
  for (let i = 0; i < NC; i++) {
    const c = C[i], P = c.p; let inf = S.I[i];
    if (S.R[i] > 0) { let b = 0; if (s.reinf) b += S.R[i] * s.reinf; if (b) S.R[i] = Math.max(0, S.R[i] - b); if (s.relapse && rnd() < .3) { const q = S.R[i] * s.relapse; S.R[i] -= q; inf += q; } }
    if (inf > 0) {
      const sus = Math.max(0, P - inf - S.D[i] - S.R[i]);
      let add = beta(S, i, s) * (inf + (s.let > 0 ? S.D[i] * s.corpse : 0)) * Math.pow(sus / P, .7);
      if (hatch) add += inf * s.hatch; if (S.D[i] > P * .4) add += sus * .03; // a fallen country has nowhere left to hide
      if (inf < 50 && rnd() < .5) add += 1; if (sus < 60 + P * .0015) add = sus; add = Math.min(add, sus); inf += add;
      let die = inf * s.let * .0009 * late * [s.letPoor, 1, s.letRich][wealth(S, i)] * (1 + (S.worn || 0) / 220) * (wealth(S, i) === 2 ? .85 : 1.05) * (S.col[i] ? 1.12 : 1); if (inf < P * .08 && sus > P * .25) die = inf < 400 && sus > 400 ? 0 : Math.min(die, add * .75); // carriers outlive a young outbreak
      if (inf < 400 && sus > 400) die = 0; else if (s.let > 3 && inf < 80) die = inf * rnd() * .5; die = Math.min(inf, die); inf -= die; S.D[i] += die;
      if (s.famine && inf > P * .2) { const q = Math.max(0, P - inf - S.D[i] - S.R[i]) * s.famine; S.D[i] += q; }
      if (S.cure >= 100) { const heal = Math.min(inf, (inf * .07 + 30) * s.heal); inf -= heal; S.R[i] += heal; }
      if (inf < 1) { inf = 0; if (P - S.D[i] - S.R[i] < 3 || S.D[i] > P * .5) S.D[i] = Math.max(0, P - S.R[i]); }
      const pr = Math.pow(inf / P, .42);
      for (const j of c.nb) { if (S.hit[j]) continue; const open = S.land[i] === 1 && S.land[j] === 1 ? 1 : s.leak + (s.land > 1 ? .12 * s.land : 0); if (rnd() < pr * .045 * open * s.land * (.4 + Math.min(1, C[j].p / 3e7))) infect(S, j, 8, i); }
    }
    S.I[i] = inf = Math.max(0, inf); if (S.cure < 100 && S.D[i] > 0 && inf < 1 && P - S.D[i] < 60) { S.D[i] = P; S.R[i] = 0; }
    if (S.cure >= 100) { const sus = P - S.D[i] - S.I[i] - S.R[i]; if (sus > 0) S.R[i] += Math.min(sus, sus * .05 + 100); }
    const fr = S.I[i] / P, dd = clamp(S.D[i] / P, 0, 1), alive = Math.max(0, P - S.D[i]);
    // fear: what a country sees at home, plus what it hears from the rest of the world
    const fear = S.seen ? clamp((s.show / 34) * Math.pow(fr, .3) + Math.pow(dd, .38) * 1.1 + S.alarm * .75 + dread + wait, 0, 1) : 0;
    S.al[i] += (fear - S.al[i]) * .035; if (dd > .7) S.al[i] *= .97; const th = S.stance[i] / df.aware;
    collapse(S, i, s, fr, dd);
    if (dd < .5 && S.col[i] !== 2) { if (S.al[i] > .42 * th && S.air[i] === 1) shut(S, i, 'air'); if (S.al[i] > .52 * th && S.land[i] === 1) shut(S, i, 'land'); if (S.al[i] > .62 * th && S.sea[i] === 1) shut(S, i, 'sea'); }
    if (alive < P * .35 && !S.fell[i]) { S.fell[i] = 1; S.ev.push({ k: 'fall', i }); } if (S.fell[i] || S.col[i] > 3) ground(S, i); else if (S.seen && S.tD > WORLD * .32 && rnd() < .05) for (const k of ['air', 'sea']) if (S[k][i] === 1) S[k][i] = 0; // with so many dead nobody lets a ship in
    if (!S.react[i] && S.al[i] > .3 && dd < .4 && rnd() < .05) { S.react[i] = [1, 2, 3, 4][pickW(4, k => [1.1, 1, .7, .8][k])]; S.ev.push({ k: 'react', i }); } if (S.react[i] === 3 && dd < .12) S.al[i] *= .985;
    research += [1, .95, .72, .68, .1][S.col[i]] * (S.react[i] === 3 ? .5 : S.react[i] === 4 ? 1.12 : 1) * (climate(S, i) === 'hot' ? s.hotRes : 1) * c.brain * S.al[i] * Math.pow(alive / P, 1.4) * (1 - fr * Math.min(.95, .55 + s.ctrl));
    I += S.I[i]; D += S.D[i]; R += S.R[i]; worry += S.al[i] * alive;
  }
  if (S.day % 365 === 355 || S.day % 365 === 172) S.ev.push({ k: 'season', n: S.day % 365 === 355 });
  S.tI = I; S.tD = D; S.tR = R; const touched = (I + D) / WORLD; if (touched > .85) S.worn = (S.worn || 0) + 1; // a world this ill wears out
  S.alert = D < WORLD ? worry / (WORLD - D) : 0; // the average alarm of the living, 0 to 1
  // Detection. Each day the symptoms, the cases and the deaths add evidence; at 100% the doctors have found it. Below 3,000 carriers nobody notices
  if (!S.seen) { S.rate = 0; if (I > 3000) {
    const part = [s.show * .0035, touched * (S.awake ? .12 : .05), D > 100 ? .06 : 0], sum = (part[0] + part[1] + part[2]) * df.aware * s.det * (I < 1e7 ? s.early : 1), add = -Math.log(1 - Math.min(.95, sum)) / S.limit;
    if (sum > 0) { S.rate = add; const got = Math.min(add, 1 - S.det); part.forEach((v, k) => S.why[k] += got * v / (part[0] + part[1] + part[2])); S.det = Math.min(1, S.det + add); if (S.det > .9999) { S.det = 1; S.seen = S.day; S.ev.push({ k: 'seen' }); } } } }
  S.alarm = S.seen ? clamp((s.show / 60) * Math.pow(touched, .22) + Math.pow(D / WORLD, .3) * .9 + Math.min(.22, (S.day - S.seen) * .0005) + (S.cure > 60 ? .1 : 0), 0, 1) * df.aware : 0;
  if (S.seen && S.cure < 100 && S.hold < S.day) {
    const before = S.cure; S.cure = Math.min(100, S.cure + (research / BRAINS) * 1.85 * df.cure * s.slowMul * (S.cure > 75 ? s.end : 1) * (1 + S.labs.reduce((a, i) => a + LABS[labOf(S, i).k].res, 0)));
    for (const m of [25, 50, 75]) if (before < m && S.cure >= m) S.ev.push({ k: 'cure', m }); if (S.cure >= 100) S.ev.push({ k: 'cured' });
    if (S.alarm > .12 && S.labs.length < 3 + S.diff * 2 && S.day - S.labDay > 34 - S.diff * 6) { S.labDay = S.day; const i = pickW(NC, i => S.labs.includes(i) || S.D[i] > C[i].p * .3 || S.I[i] < 1 ? 0 : C[i].brain); if (i >= 0) openLab(S, i); }
    if (rnd() < .035 && S.cure > 2) { const i = pickW(NC, i => S.D[i] > C[i].p * .5 ? 0 : C[i].brain * S.al[i]); if (i >= 0) orb(S, i, 'cure', 1); }
  }
  workLabs(S); for (const i of S.labs) if (S.D[i] >= C[i].p * .6) { S.labs = S.labs.filter(x => x !== i); if (S.lab) delete S.lab[i]; }
  if (s.sab) for (const i of S.labs) if (S.I[i] > C[i].p * .1 && rnd() < s.sab) { dropLab(S, i); S.ev.push({ k: 'sab', i }); break; }
  // planes and ships
  const go = (kind, p, days, mul) => {
    if (rnd() > p * Math.pow(Math.max(0, 1 - D / WORLD), 1.5)) return; const lives = i => 1 - S.D[i] / C[i].p, a = pickW(NC, i => S[kind][i] === 1 ? lives(i) * C[i].traffic * (kind === 'sea' ? (C[i].nb.length ? 1 : 2) : 1) : 0); if (a < 0) return;
    const b = pickW(NC, i => i !== a && (S[kind][i] === 1 || (S[kind][i] === 0 && lives(i) > .5 && rnd() < s.leak)) ? lives(i) * (C[i].traffic + 2200) * (C[i].nb.length ? 1 : 2.4) * (S.hit[i] ? 1 : 1.5) : 0); if (b < 0) return;
    { let x = Math.abs(C[a].x - C[b].x); x = Math.min(x, 2000 - x); days = Math.round(days * clampD(.45 + .55 * Math.hypot(x, C[a].y - C[b].y) / 480, .5, 1.7)); } // a longer way takes longer
    S.trips.push({ k: kind, a, b, t: 0, d: days, sick: S.I[a] > 0 && rnd() < Math.min(.95, Math.pow(S.I[a] / C[a].p, .36) * mul) });
  };
  for (let k = S.scen === 'move' ? 2 : 1; k--;) { go('air', .8, 6, s.air * .8); go('air', .4, 6, s.air * .8); go('sea', .5, 20, s.sea * .8); }
  // refugee boats ignore closed ports once the dying starts
  if (D > WORLD * .04 && S.nCountries < NC && rnd() < .11) { const b = pickW(NC, i => S.hit[i] ? 0 : 1), a = pickW(NC, i => C[i].s && S.I[i] > 0 && S.D[i] < C[i].p * .97 ? C[i].traffic : 0); if (a >= 0 && b >= 0) S.trips.push({ k: 'sea', a, b, t: 0, d: 16, sick: rnd() < .4, ref: 1 }); }
  if (D > WORLD * .8 && S.nCountries < NC && I > 0) for (let i = 0; i < NC; i++) if (!S.hit[i] && rnd() < .02) infect(S, i, 60); // survivors look for the last clean places
  for (const t of S.trips) if (++t.t >= t.d && t.sick) infect(S, t.b, 12, t.a); S.trips = S.trips.filter(t => t.t < t.d && !(t.t < t.d * .5 && S.fell[t.a] && S.fell[t.b]));
  // DNA: only new ground pays. Each person, country and death counts once, so waiting earns nothing
  const worth = earned(S, touched, D / WORLD) * (G.dna || 1) * df.dna * s.dna * (has(S, 'twin') ? 1.2 : 1); if (worth > S.paid + S.owe) S.owe = worth - S.paid;
  if (S.owe >= 2 && S.orbs.length < 9 && rnd() < .16) { const v = S.owe >= 6 ? 3 : 2, i = S.lastNew >= 0 && S.I[S.lastNew] > 0 ? S.lastNew : pickW(NC, i => S.I[i] > 0 ? Math.sqrt(S.I[i]) : 0); S.lastNew = -1; if (i >= 0) { orb(S, i, 'dna', v); S.owe -= v; S.paid += v; } }
  // free mutations
  if (s.mut && rnd() < s.mut) { const o = Object.values(G.nodes).filter(n => n.sym && !S.has[n.id] && (!n.prev || S.has[n.prev]) && (n.sev < 5 || touched > .75 || (n.sev < 9 && rnd() < .12))); if (o.length) { const n = o[Math.floor(rnd() * o.length)]; gain(S, n); S.ev.push({ k: 'mut', n }); } }
  // one of three
  if (S.mile < MILE.length && I + D > MILE[S.mile]) { S.mile++; S.offer = offer(S); S.ev.push({ k: 'offer' }); }
  if (S.day % 5 === 0) S.hist.push([Math.round(I), Math.round(D), +S.cure.toFixed(1)]);
  if (WORLD - D < 1) end(S, 'win'); else if (I < 1 && !(s.relapse && R > 1 && S.cure >= 100)) end(S, S.cure >= 100 ? 'cure' : 'burn'); else if (S.cure < 100) { if (S.uses < 4) S.curedOn = 0; } else { S.curedOn ||= S.day; if (S.day - S.curedOn > 220) end(S, 'cure'); }
}
function offer(S) { const G = STRAINS[S.type], pool = CARDS.filter(c => !has(S, c.id) && !(c.id === 'mole' && !S.seen) && !(['night'].includes(c.id) && histOf(S) && !histOf(S).air) && !(c.id === 'charge' && G.pw.once) && !(c.id === 'wave' && S.nCountries > NC - 8)), o = []; while (o.length < 3 && pool.length) o.push(pool.splice(pickW(pool.length, i => pool[i].r ? .45 : 1), 1)[0].id); return o; }
function swap(S) { if (!S.swap || !S.offer) return false; const old = S.offer; S.swap = 0; S.offer = null; for (let k = 0; k < 30 && (!S.offer || S.offer.some(id => old.includes(id))); k++) S.offer = offer(S); return true; }
function shut(S, i, k) { S[k][i] = 0; if (S.ev.length < 30) S.ev.push({ k: 'shut', i, w: k }); }
function end(S, how) {
  S.over = how; S.hist.push([S.tI, S.tD, S.cure]);
  S.score = Math.round((how === 'win' ? 40000 + Math.max(0, 1500 - S.day) * 40 + (100 - S.cure) * 150 : 20000 * S.tD / WORLD + 5000 * S.nCountries / NC) * (.5 + DIFF[S.diff].s * .5) * SCENS[S.scen].x); S.ev.push({ k: 'end' });
}
