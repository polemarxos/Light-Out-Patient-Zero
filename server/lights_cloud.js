#!/usr/bin/env node
/* Cloud saves of Lights Out: Patient Zero.
   Requests come through the board-games message server of this machine (mosquitto-bg), so no port is opened and no other setting changes.
   Every request is sealed for this server (P-256 key agreement + the key of the app, AES-256-GCM). The app gets that key when it is built,
   from a secret of the repo. A copy of the repo does not have it, and without it the server does not even answer.
   What the server keeps: sealed saves (only the player's password opens them) and fingerprints of the proofs, never a password.
     lights_cloud.js            run
     lights_cloud.js status     what is kept
     lights_cloud.js key        the text for the repo secret CLOUD_KEY
     lights_cloud.js newkey     a new key for the next version. The old one still works, so older versions of the game do too
     lights_cloud.js dropold    from now on only the newest key works */
'use strict';
const net = require('net'), fs = require('fs'), path = require('path'), C = require('crypto');
const DATA = process.env.DATA || '/var/lib/lights-cloud', HOST = process.env.MQTT_HOST || '127.0.0.1', PORT = +(process.env.MQTT_PORT || 1884);
const RQ = 'bg/lights/v1/rq', RS = 'bg/lights/v1/rs/', MAX = 400000, MAX_ACC = 20000, MAX_ALL = 3e9, COPIES = 5, COPY_EVERY = 6 * 36e5, DAYS = 14;
const b64 = b => Buffer.from(b).toString('base64'), un = s => Buffer.from(String(s), 'base64'), sha = b => C.createHash('sha256').update(b).digest();
const write = (f, d) => { fs.mkdirSync(path.dirname(f), { recursive: true }); const h = fs.openSync(f + '~', 'w', 0o600); fs.writeSync(h, d); fs.fsyncSync(h); fs.closeSync(h); fs.renameSync(f + '~', f); };
const read = f => { try { return JSON.parse(fs.readFileSync(f, 'utf8')); } catch { return null; } };

/* ---- keys ---- */
const KF = DATA + '/key.json';
function keys() { let k = read(KF); if (!k) { if (fs.existsSync(KF)) throw Error('key.json cannot be read'); const e = C.createECDH('prime256v1'); e.generateKeys(); k = { priv: b64(e.getPrivateKey()), app: [b64(C.randomBytes(32))] }; write(KF, JSON.stringify(k)); } return k; }
const pub = k => { const e = C.createECDH('prime256v1'); e.setPrivateKey(un(k.priv)); return e; };
const text = k => 'LO1.' + b64(pub(k).getPublicKey()) + '.' + k.app[k.app.length - 1];

/* ---- the accounts and the saves ---- */
const A = id => `${DATA}/a/${id}.json`, V = id => `${DATA}/s/${id}.json`, OLD = (id, n) => `${DATA}/o/${id}.${n}.json`;
const ID = /^[0-9a-f]{24}$/, str = (o, ...k) => k.every(x => typeof o[x] === 'string' && o[x].length > 0 && o[x].length < 600);
const bad = new Map(), born = []; let count = 0, bytes = 0;
const same = (a, b) => { const x = un(a), y = sha(un(b)); return x.length === y.length && C.timingSafeEqual(x, y); };
const err = e => ({ err: e });
function guard(id) { const b = bad.get(id); return b && b.n >= 10 && Date.now() - b.t < 9e5; }
function miss(id) { const b = bad.get(id); if (!b || Date.now() - b.t > 9e5) { if (bad.size > 5000) bad.clear(); bad.set(id, { n: 1, t: Date.now() }); } else b.n++; }
const OPS = {
  salt(q) { const a = read(A(q.id)); return a ? { salt: a.salt, rsalt: a.rsalt, iter: a.iter } : err('nouser'); },
  new(q) {
    if (!str(q, 'salt', 'rsalt', 'wrapP', 'wrapR', 'authP', 'authR', 'authD') || !(q.iter >= 1e5 && q.iter <= 2e6)) return err('bad'); if (fs.existsSync(A(q.id))) return err('taken');
    while (born.length && Date.now() - born[0] > 36e5) born.shift(); if (born.length >= 60 || count >= MAX_ACC) return err('busy'); born.push(Date.now()); count++;
    write(A(q.id), JSON.stringify({ salt: q.salt, rsalt: q.rsalt, iter: q.iter, wrapP: q.wrapP, wrapR: q.wrapR, hP: b64(sha(un(q.authP))), hR: b64(sha(un(q.authR))), hD: b64(sha(un(q.authD))), t: Date.now() })); return { ok: 1 };
  },
  in(q) { const a = read(A(q.id)); if (!a) return err('nouser'); if (guard(q.id)) return err('wait'); const rec = !!q.rec; if (!str(q, 'auth') || !same(rec ? a.hR : a.hP, q.auth)) { miss(q.id); return err(rec ? 'badr' : 'badp'); } bad.delete(q.id); return { wrap: rec ? a.wrapR : a.wrapP }; },
  pw(q) { const a = read(A(q.id)); if (!a) return err('nouser'); if (guard(q.id)) return err('wait'); if (!str(q, 'auth', 'salt', 'wrapP', 'authP') || !same(a.hR, q.auth)) { miss(q.id); return err('badr'); } a.salt = q.salt; a.wrapP = q.wrapP; a.hP = b64(sha(un(q.authP))); write(A(q.id), JSON.stringify(a)); return { ok: 1 }; },
  look: q => data(q, () => { const s = read(V(q.id)); return s ? { rev: s.rev, t: s.t, dev: s.dev } : { rev: 0 }; }),
  get: q => data(q, () => read(V(q.id)) || { rev: 0 }),
  put: q => data(q, () => {
    if (typeof q.d !== 'string' || !q.d || q.d.length > MAX || typeof q.dev !== 'string' || q.dev.length > 40) return err('bad'); const s = read(V(q.id)), rev = s ? s.rev : 0; if (q.base !== rev) return { err: 'newer', rev }; if (bytes + q.d.length > MAX_ALL) return err('busy');
    if (s) { let t = 0; try { t = fs.statSync(OLD(q.id, 1)).mtimeMs; } catch {} if (Date.now() - t > COPY_EVERY) { for (let i = COPIES - 1; i; i--) try { fs.renameSync(OLD(q.id, i), OLD(q.id, i + 1)); } catch {} write(OLD(q.id, 1), JSON.stringify(s)); bytes += s.d.length; } }
    const t = Date.now(); write(V(q.id), JSON.stringify({ rev: rev + 1, t, dev: q.dev, d: q.d })); bytes += q.d.length - (s ? s.d.length : 0); return { rev: rev + 1, t };
  }),
  del: q => data(q, () => { for (const f of [A(q.id), V(q.id), ...Array.from({ length: COPIES }, (_, i) => OLD(q.id, i + 1))]) try { fs.unlinkSync(f); } catch {} count--; return { ok: 1 }; }),
};
function data(q, f) { const a = read(A(q.id)); if (!a) return err('nouser'); if (!str(q, 'auth') || !same(a.hD, q.auth)) return err('out'); return f(); }

/* ---- one request ---- */
function answer(raw, K, e) {
  if (raw.length > MAX * 1.6) return null; let m; try { m = JSON.parse(raw); } catch { return null; } if (!m || !str(m, 'e', 'n') || typeof m.c !== 'string') return null; let z; try { z = e.computeSecret(un(m.e)); } catch { return null; }
  for (const app of [...K.app].reverse()) { // the newest key first
    const k = Buffer.from(C.hkdfSync('sha256', z, un(app), 'lights-out-1', 64)); let q; try { const c = un(m.c), d = C.createDecipheriv('aes-256-gcm', k.subarray(0, 32), un(m.n)); d.setAuthTag(c.subarray(-16)); q = JSON.parse(Buffer.concat([d.update(c.subarray(0, -16)), d.final()])); } catch { continue; }
    if (!q || !/^[A-Za-z0-9_-]{16,40}$/.test(q.r) || !ID.test(q.id) || !Object.hasOwn(OPS, q.op)) return null; let o; try { o = OPS[q.op](q); } catch (x) { console.log('error in', q.op, x.message); o = err('busy'); }
    const iv = C.randomBytes(12), s = C.createCipheriv('aes-256-gcm', k.subarray(32), iv); return [RS + q.r, JSON.stringify({ n: b64(iv), c: b64(Buffer.concat([s.update(JSON.stringify(o)), s.final(), s.getAuthTag()])) })];
  } return null; // someone without the key: silence
}

/* ---- MQTT 3.1.1, only what is needed ---- */
const S = s => { const b = Buffer.from(s); return Buffer.concat([Buffer.from([b.length >> 8, b.length & 255]), b]); };
const pkt = (h, ...p) => { const b = Buffer.concat(p), l = []; let n = b.length; do { l.push(n % 128 | (n > 127 ? 128 : 0)); n = Math.floor(n / 128); } while (n); return Buffer.concat([Buffer.from([h, ...l]), b]); };
function run() {
  const K = keys(), e = pub(K); for (const d of ['a', 's', 'o', 'daily']) fs.mkdirSync(`${DATA}/${d}`, { recursive: true }); count = fs.readdirSync(DATA + '/a').length; for (const d of ['s', 'o']) for (const f of fs.readdirSync(`${DATA}/${d}`)) bytes += fs.statSync(`${DATA}/${d}/${f}`).size;
  const s = net.connect(PORT, HOST); let buf = Buffer.alloc(0), seen = Date.now(); const end = w => { console.log('lost the message server:', w); process.exit(1); };
  s.on('error', x => end(x.message)); s.on('close', () => end('closed')); s.on('connect', () => s.write(pkt(0x10, S('MQTT'), Buffer.from([4, 2, 0, 60]), S('lights-cloud-' + process.pid))));
  s.on('data', d => { seen = Date.now(); buf = Buffer.concat([buf, d]); for (;;) {
    let n = 0, m = 1, i = 1, ok = false; while (i < buf.length && i < 5) { n += (buf[i] & 127) * m; m *= 128; if (buf[i++] < 128) { ok = true; break; } } if (!ok || buf.length < i + n) return; const h = buf[0], b = buf.subarray(i, i + n); buf = buf.subarray(i + n);
    if (h === 0x20) { if (b[1]) end('refused'); s.write(pkt(0x82, Buffer.from([0, 1]), S(RQ), Buffer.from([0]))); } else if (h === 0x90) { console.log('connected'); }
    else if (h >> 4 === 3) { const k = b.readUInt16BE(0); if (h & 6 || h & 1) continue; const a = answer(b.subarray(2 + k), K, e); if (a) s.write(pkt(0x30, S(a[0]), Buffer.from(a[1]))); } } });
  setInterval(() => { if (Date.now() - seen > 100000) end('no answer'); s.write(Buffer.from([0xc0, 0])); daily(); }, 30000);
}
function daily() { const f = `${DATA}/daily/saves-${new Date().toISOString().slice(0, 10)}.tar.gz`; if (fs.existsSync(f) || fs.existsSync(f + '~')) return; require('child_process').execFile('tar', ['-czf', f + '~', '-C', DATA, 'a', 's'], x => { try { x ? fs.unlinkSync(f + '~') : fs.renameSync(f + '~', f); } catch {} for (const o of fs.readdirSync(DATA + '/daily').filter(q => q.endsWith('.gz')).sort().slice(0, -DAYS)) fs.unlinkSync(`${DATA}/daily/${o}`); }); }

const c = process.argv[2];
if (c === 'key') console.log(text(keys()));
else if (c === 'newkey') { const k = keys(); k.app.push(b64(C.randomBytes(32))); write(KF, JSON.stringify(k)); console.log(text(k)); }
else if (c === 'dropold') { const k = keys(); k.app = k.app.slice(-1); write(KF, JSON.stringify(k)); console.log('Only the newest key works now'); }
else if (c === 'status') { const l = d => { try { return fs.readdirSync(`${DATA}/${d}`); } catch { return []; } }, s = l('s').map(f => fs.statSync(`${DATA}/s/${f}`)); console.log(`Lights Out: ${l('a').length} λογαριασμοί, ${s.length} αποθηκεύσεις, ${(s.reduce((a, f) => a + f.size, 0) / 1024).toFixed(0)} KB\nΤελευταία: ${s.length ? new Date(Math.max(...s.map(f => f.mtimeMs))).toLocaleString('el-GR') : 'καμία'}\nΗμερήσια αντίγραφα: ${l('daily').length}, κλειδιά που ισχύουν: ${keys().app.length}`); }
else run();
