{
const $ = s => document.querySelector(s), esc = s => String(s).replace(/[&<>"']/g, c => '&#' + c.charCodeAt(0) + ';');
const store = { get(k) { try { return JSON.parse(localStorage.getItem('omega.' + k)); } catch { return null; } }, set(k, v) { try { localStorage.setItem('omega.' + k, JSON.stringify(v)); } catch {} } };
/* ---------- beta: every new version starts from zero. Set BETA to false when the beta ends ---------- */
const VERSION = '1.1.1', BETA = true, KEEP = ['lang', 'mute', 'muteM', 'guide', 'season', 'gfx'];
let news = false, wiped = false;
if (BETA && store.get('season') !== VERSION) {
  try { const old = Object.keys(localStorage).filter(k => k.startsWith('omega.') && !KEEP.includes(k.slice(6))); wiped = old.length > 0; old.forEach(k => localStorage.removeItem(k)); } catch {}
  store.set('season', VERSION); news = true;
}
let L = store.get('lang') ?? (/^el/.test(navigator.language) ? 0 : 1), mute = store.get('mute') || false;
const t = k => T[k][L], tx = a => a[L], cn = i => L ? C[i].en : C[i].el, loc = () => L ? 'en' : 'el', img = ic => `<img src="a/i_${ic}.webp" alt="">`, form = (k, n) => `a/p_${k}${n}.webp`;
const X = '<svg class="i" viewBox="0 0 24 24"><path d="M5.500 4 12 10.500 18.500 4 20 5.500 13.500 12 20 18.500 18.500 20 12 13.500 5.500 20 4 18.500 10.500 12 4 5.500z"/></svg>';
const num = v => { v = Math.round(v * (S && HIST[S.scen] ? HIST[S.scen].pop : 1)); if (v < 1e4) return v.toLocaleString(loc()); const [d, u] = v < 1e6 ? [1e3, L ? 'k' : ' χιλ.'] : v < 1e9 ? [1e6, L ? 'M' : ' εκ.'] : [1e9, L ? 'bn' : ' δισ.'], q = v / d; return q.toLocaleString(loc(), { maximumFractionDigits: q < 100 ? 1 : 0 }) + u; };
const app = $('#app'), stage = $('#game');
let S = null, speed = 0, held = 1, sel = -1, node = null, sheet = null, acc = 0, dirty = true, aim = false, rot = false, W = 0, H = 0, shown = 1;

/* ---------- landscape: a phone held upright gets the page turned on its side ---------- */
function layout() {
  const w = innerWidth, h = innerHeight; rot = h > w && w < 760; W = rot ? h : w; H = rot ? w : h;
  app.classList.toggle('rot', rot); app.classList.toggle('sm', W < 800); $('#app').classList.toggle('xs', W < 700); app.style.width = W + 'px'; app.style.height = H + 'px'; app.style.setProperty('--aw', W + 'px'); app.style.transform = rot ? `translateX(${w}px) rotate(90deg)` : ''; if (S) fit(false);
}
const local = e => rot ? [e.clientY, innerWidth - e.clientX] : [e.clientX, e.clientY];
const INAPP = /LightsOutApp/.test(navigator.userAgent); // set by the Android shell
function goFull() { if (INAPP || !matchMedia('(pointer:coarse)').matches) return; try { document.documentElement.requestFullscreen?.()?.then(() => screen.orientation?.lock?.('landscape')).catch(() => {}); } catch {} }

/* ---------- sound ---------- */
let AC = null, muteM = store.get('muteM') || false, out = null, mus = null; const FXF = { pop: 'dna', cure: 'cure', lab: 'lab', flask: 'flask', buy: 'buy', pow: 'pow', card: 'card', tap: 'tap', bad: 'bad' }, bus = {}, buf = {}, lastFx = {};
function audio() {
  try {
    if (!AC) {
      AC = new (window.AudioContext || window.webkitAudioContext)(); out = AC.createDynamicsCompressor(); out.threshold.value = -5; out.ratio.value = 12; out.attack.value = .002; out.release.value = .12; out.connect(AC.destination); mus = AC.createGain(); mus.connect(out); for (const k of ['pop', 'cure', 'lab', 'flask', 'buy', 'pow', 'card', 'tap', 'bad']) load('t_' + FXF[k]).catch(() => {});
      // two layers of the same length: the rhyme is always there, the dread rises with the dead. The children take over at the end
      Promise.all(['rosie_a', 'rosie_b'].map(load)).then(bs => { const T = AC.currentTime + .1; bs.forEach((b, i) => { const s = AC.createBufferSource(), g = AC.createGain(), f = AC.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = i ? 500 : 7000; g.gain.value = 0; s.buffer = b; s.loop = true; s.loopStart = Math.min(.03, b.duration); s.loopEnd = Math.min(b.duration, .03 + 71.04); s.connect(f).connect(g).connect(mus); s.start(T); bus['ab'[i]] = { g, f }; }); mood(); }).catch(() => {});
      load('finale').then(mood).catch(() => {});
      ['s_fall', 's_bell', 's_siren', 's_radio', 's_cough1', 's_cough2', 's_whisper'].forEach(k => load(k).catch(() => {}));
    }
    if (AC.state === 'suspended') AC.resume();
  } catch {}
}
function finale(go) { // intro and two verses once, then the second verse over and over
  if (!go) { if (bus.c) { bus.c.g.gain.setTargetAtTime(0, AC.currentTime, .4); bus.c.s.stop(AC.currentTime + 3); bus.c = null; } return; }
  if (bus.c || !buf.finale) return; const s = AC.createBufferSource(), g = AC.createGain(); g.gain.value = 0; s.buffer = buf.finale; s.loop = true; s.loopStart = 26.08 + .03; s.loopEnd = 48.16 + .03; s.connect(g).connect(mus); s.start(); bus.c = { s, g };
}
async function load(k) { const r = await fetch(`a/m/${k}.mp3`); return buf[k] = await AC.decodeAudioData(await r.arrayBuffer()); }
function mood() { // music follows the game
  if (!AC || !bus.a) return; const t = AC.currentTime, d = S ? clamp(S.tD / WORLD, 0, 1) : 0, w = S ? clamp((S.tI + S.tD) / WORLD, 0, 1) : 0, on = muteM || document.hidden ? 0 : 1, q = sheet && sheet !== 'end' ? .7 : 1;
  // three in ten left alive: the children start at once and replace the music
  const sing = d >= .7 && S.over !== 'cure'; finale(sing); bus.sing = sing; const m = on * q * (sing && bus.c ? 0 : 1);
  bus.a.g.gain.setTargetAtTime(m * (.34 - d * .1), t, .8); if (bus.c) bus.c.g.gain.setTargetAtTime(on * (sheet && sheet !== 'end' ? .5 : .85), t, .1); bus.b.g.gain.setTargetAtTime(m * (S ? .03 + Math.pow(w, .5) * .10 + Math.pow(d, .45) * .34 : 0), t, sing ? .8 : 1.6); bus.b.f.frequency.setTargetAtTime(500 + 6500 * Math.pow(Math.max(d, w * .3), .6), t, 2);
}
function play(k, v = .5, gap = 0) { if (mute || !AC || !buf[k] || document.hidden) return; const n = performance.now(); if (gap && n - (lastFx[k] || -1e9) < gap) return; lastFx[k] = n; const s = AC.createBufferSource(), g = AC.createGain(), p = AC.createStereoPanner?.(); s.buffer = buf[k]; g.gain.value = v; s.playbackRate.value = .94 + Math.random() * .12; if (p) { p.pan.value = Math.random() * 1.2 - .6; s.connect(g).connect(p).connect(out); } else s.connect(g).connect(out); s.start(); }
const LOUD = { pop: .95, cure: .85, lab: 1, flask: .6, buy: .9, pow: 1, card: .6, tap: .75, bad: .55 };
function snd(k) { // touch sounds: always in front, the music steps back for a moment
  audio(); const b = buf['t_' + FXF[k]]; if (mute || !AC || !b) return; const t = AC.currentTime, s = AC.createBufferSource(), g = AC.createGain(); s.buffer = b; s.playbackRate.value = k === 'pop' ? .9 + Math.random() * .25 : .97 + Math.random() * .06; g.gain.value = LOUD[k]; s.connect(g).connect(out); s.start();
  if (k !== 'tap') { const m = mus.gain, d = Math.min(1.1, b.duration * .7); m.cancelScheduledValues(t); m.setTargetAtTime(.38, t, .015); m.setTargetAtTime(1, t + d, .22); }
}
addEventListener('pointerdown', audio, { once: true });
addEventListener('click', e => { const b = e.target.closest?.('button'); if (b && !b.matches('#buyB,#dropB,#labB,[data-card],#pwB')) snd('tap'); });

/* ---------- title ---------- */
const ORDER = Object.keys(STRAINS), isOpen = k => { const i = ORDER.indexOf(k); return i < 1 || !!(store.get('prog')?.s || {})[ORDER[i - 1]]; }; // each win opens the next strain
const set = Object.assign({ type: 'virus', diff: 1, scen: 'std' }, store.get('set3')); if (!STRAINS[set.type]) set.type = 'virus'; if (!isOpen(set.type)) { set.type = ORDER.filter(isOpen).pop(); set.scen = 'std'; } if (!SCENS[set.scen]) set.scen = 'std'; if (!DIFF[set.diff] || DIFF[set.diff].off) set.diff = 1; if (!ZERO.some(z => z.id === set.zero)) set.zero = 'trav';
function title() {
  document.documentElement.lang = loc(); const G = STRAINS[set.type], c = SCENS[set.scen], best = (store.get('best3') || {})[set.type + set.diff]; $('#bookB').textContent = t('book'); $('#achB').textContent = `${t('ach')} ${Object.keys(store.get('ach') || {}).length}/${ACH.length}`; $('#sub').textContent = t('sub'); { const p = legacy(); $('#legB').textContent = `${t('leg')} ${p.perks.length}/${PERKS.length}`; $('#legB').classList.toggle('new', p.perks.length > worn(p).length && worn(p).length < 4); } $('#exitB').textContent = t('exit'); $('#betaB').hidden = !BETA; $('#betaB').setAttribute('aria-label', t('betaT')); $('#exitB').hidden = !/Electron/.test(navigator.userAgent); $('#hero img').src = form(set.type, 1);
  document.querySelectorAll('#lang button').forEach(b => b.setAttribute('aria-pressed', b.dataset.l == L));
  $('#types').innerHTML = Object.entries(STRAINS).map(([k, v]) => `<button data-t="${k}" class="${isOpen(k) ? '' : 'shut'}" aria-pressed="${k === set.type}"><img src="${form(k, 1)}" alt="">${isOpen(k) ? '' : `<i>${img('lock')}</i>`}${tx(v.n).replace(/ .*/, '')}</button>`).join('');
  $('#tn').textContent = tx(G.n); $('#desc').textContent = tx(G.d); $('#pwi').innerHTML = `${img(G.pw.ic)}<span>${t('power')}: <b>${tx(G.pw.n)}</b><br>${tx(G.pw.d)}</span>`;
  $('#scB').innerHTML = `${img(c.ic)}<span><small>${t('scen')}</small>${tx(c.n)}</span>${best ? `<span style="text-align:right"><small>${t('best')}</small>${best.toLocaleString(loc())}</span>` : ''}`;
  $('#diff').innerHTML = DIFF.map((d, i) => d.off ? '' : `<button data-d="${i}" aria-pressed="${i === set.diff}">${tx(d.n)}</button>`).join('');
  $('#nm').placeholder = tx(G.def); $('#nm').setAttribute('aria-label', t('name')); { const ok = isOpen(set.type); $('#startB').disabled = !ok; $('#nm').hidden = !ok; $('#startB').textContent = ok ? t('start') : `${t('needwin')}: ${tx(STRAINS[ORDER[ORDER.indexOf(set.type) - 1]].n)}`; $('#hero').classList.toggle('shut', !ok); } $('#howB').textContent = t('how');
  const sv = store.get('save4'); $('#contB').hidden = !(sv && !sv.over && sv.start >= 0 && sv.v === 5); $('#howB').hidden = !$('#contB').hidden; if (sv) $('#contB').textContent = `${t('cont')}: ${sv.name}, ${t('day').toLowerCase()} ${sv.day}`;
}
// the legacy: perks = the open ones, eq = the four places on the DNA
function legacy() { const p = store.get('prog') || {}; p.s ||= {}; p.h ||= {}; p.perks = (p.perks || []).filter(id => PERK[id]); p.eq = [0, 1, 2, 3].map(i => p.perks.includes(p.eq?.[i]) ? p.eq[i] : null); return p; }
const worn = p => p.eq.filter(Boolean); let leg = null;
function wear(id) { const p = legacy(), i = p.eq.indexOf(id), f = p.eq.indexOf(null); if (i >= 0) p.eq[i] = null; else if (f >= 0) p.eq[f] = id; else return false; store.set('prog', p); return true; }
const keep = () => { store.set('set3', set); title(); };
$('#lang').onclick = e => { const b = e.target.closest('button'); if (b) { L = +b.dataset.l; store.set('lang', L); title(); } };
$('#types').onclick = e => { const b = e.target.closest('button'); if (b) { set.type = b.dataset.t; if (HIST[set.scen] && HIST[set.scen].type !== set.type) set.scen = 'std'; keep(); snd('pop'); } };
$('#diff').onclick = e => { const b = e.target.closest('button'); if (b) { set.diff = +b.dataset.d; keep(); } };
$('#exitB').onclick = () => window.close(); $('#howB').onclick = () => open('how'); $('#betaB').onclick = () => open('beta'); $('#bookB').onclick = () => { bookT = set.type; open('book'); }; $('#achB').onclick = () => open('ach'); $('#scB').onclick = () => open('scen'); $('#legB').onclick = () => { leg = null; open('leg'); };
$('#startB').onclick = () => { if (isOpen(set.type)) open('zero'); };
const begin = z => { set.zero = z; keep(); sheet = null; $('#sheet').hidden = true; goFull(); S = newGame(set.type, set.diff, $('#nm').value.trim() || tx(STRAINS[set.type].def), set.scen, z, worn(legacy())); enter(); hint(); if (HIST[S.scen]) { play('s_bell', .7); sel = IX[HIST[S.scen].from]; focus(sel); card(); } };
const hint = () => { const H = HIST[S.scen]; newsT = 0; say(H ? `${H.year}. ${L ? 'It began here' : 'Ξεκίνησε από εδώ'}: ${cn(IX[H.from])}. ${t('pick')}` : t(S.type === 'ice' && S.scen !== 'hot' ? 'pickcold' : 'pick'), 'good', 1e9); };
$('#contB').onclick = () => { goFull(); S = store.get('save4'); enter(); };
function show(game) { stage.hidden = !game; $('#title').hidden = game; }
function enter() { CITY.close(); show(true); sel = -1; node = null; speed = 0; held = 1; aim = false; S.st = null; shown = formOf(S); card(); $('#news span').style.opacity = 0; newsT = 0; $('#pwB img').src = `a/i_${STRAINS[S.type].pw.ic}.webp`; fit(true); if (S.start >= 0) { focus(S.start); if (S.offer) open('draft'); else setSpeed(1); } hud(); }
function leave() { CITY.close(); endTip(); save(); setSpeed(0); S = null; sheet = null; $('#sheet').hidden = $('#evo').hidden = true; show(false); title(); mood(); }
function save() { if (S && S.start >= 0 && !S.over) { const { st, ev, ...o } = S; store.set('save4', { ...o, ev: [] }); } }

/* ---------- the Earth ---------- */
const ZMAX = 16, M = 30, TW = MAP.W + 2 * M, TH = MAP.H + 2 * M, cv = $('#map'), fx = $('#fx'), fg = fx.getContext('2d'); let low = 56, V = { x: 0, y: 0, z: 1 }, DPR = 1, minZ = .2, gl = null, U = null, ID = null, IW = 0, IH = 0; const pic = {}, bits = new Uint8Array(256 * 4);
const VS = `attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}`;
const FS = `precision highp float;uniform sampler2D uBase,uLight,uPot,uId,uSky,uDayT,uData;uniform vec2 uRes,uOff,uId2;uniform float uZ,uT,uPx,uEra,uCl,uDay;uniform vec2 uSun;
vec4 look(vec2 q){float i=texture2D(uId,q).r*255.;return texture2D(uData,vec2((i+.5)/256.,.5));}
vec4 soft(vec2 q){vec2 s=q*uId2-.5,f=fract(s),b=(floor(s)+.5)/uId2,d=1./uId2;return mix(mix(look(b),look(b+vec2(d.x,0.)),f.x),mix(look(b+vec2(0.,d.y)),look(b+d),f.x),f.y);}
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+1.),f.x),f.y);}
float LAT(float y){return (((((-198.2495*y+570.9429)*y-628.3971)*y+328.2421)*y-223.0107)*y+90.0298);}float DLX(float y){return (((((-1812.2031*y+5921.9250)*y-7248.7470)*y+4504.1482)*y-1522.6607)*y+575.3949);}
void main(){vec2 s=vec2(gl_FragCoord.x,uRes.y-gl_FragCoord.y);vec2 w=(s-uRes*.5)/uZ+uOff;vec2 q=(w+${M}.)/vec2(${TW}.,${TH}.);
vec2 sc=floor(s/2.);float st=h(sc);vec3 bg=vec3(.006,.008,.014)+vec3(.8,.87,1.)*step(.9985,st)*h(sc+7.)*.55;
if(q.x<0.||q.y<0.||q.x>1.||q.y>1.){gl_FragColor=vec4(bg,1.);return;}
vec3 b=texture2D(uBase,q).rgb;vec3 c=pow(b,vec3(1.45))*.46;float sea=smoothstep(.02,.12,b.b-b.r);c*=1.+sea*1.15;c+=sea*vec3(.0,.010,.026);float far=clamp(1.-(uPx*-1.+2.7)/2.2,0.,1.);float space=step(max(max(b.r,b.g),b.b),.03);c+=bg*space;
vec3 sk=texture2D(uSky,q).rgb;float l=clamp(texture2D(uLight,q,-.7).r*(1.+far*1.5),0.,1.);float gl0=sk.r*(1.+far*.35);c+=vec3(.62,.60,.55)*sk.g*.20;l=mix(l,pow(l,1.6)*.7,uEra);
float g=n(w*.9)*.5+n(w*2.7)*.3+n(w*7.)*.2;float p=texture2D(uPot,q).r+(g-.5)*.12;vec4 d=soft(q);float raw=look(q).a;d.a=step(.9,raw);float stage=raw<.9?floor(raw*8.5+.5):0.;
float A=d.r>.002?clamp((p-(1.-d.r*1.06))/.13,0.,1.):0.;float B=d.g>.002?clamp((p-(1.-d.g*1.06))/.13,0.,1.):0.;float a=A*(1.-B);float e=4.*A*(1.-A);
float beat=.9+.1*sin(uT*2.2-p*9.+w.x*.02);
float tw=1.+.16*(n(w*3.+uT*.9)-.5);if(stage>1.5){float ph=h(floor(w*.55))*6.28;float cut=stage>2.5?.55:.25;tw*=mix(1.,smoothstep(cut-.06,cut+.06,.5+.5*sin(uT*(1.3+ph*.35)+ph)),.85);}l*=(1.-B)*tw;gl0*=1.-B;
vec3 edge=mix(vec3(1.,.55,.20),vec3(1.,.42,.10),uEra),core=mix(vec3(1.,.93,.78),vec3(1.,.66,.30),uEra);edge=mix(edge,vec3(.35,.95,.82),d.b);core=mix(core,vec3(.85,1.,.96),d.b);edge=mix(edge,vec3(1.,.07,.05),A);core=mix(core,vec3(1.,.27,.20),A);
float lum=dot(c,vec3(.33));c=mix(c,vec3(lum)*.55,B*.85);
c*=1.-a*.45;c+=a*vec3(.30,.016,.030)*(.30+g*.8)*(.55+lum*6.)*beat;c+=e*(1.-B)*vec3(.34,.04,.03)*.4;
vec3 nightC=c;float D=uDay;
if(uDay>1.5){float la=radians(LAT(q.y));float lo=radians(11.+(q.x-.4996)*DLX(q.y));float el=sin(la)*sin(uSun.y)+cos(la)*cos(uSun.y)*cos(lo-uSun.x);D=smoothstep(-.10,.10,el);}
float cl=0.;if(uCl>0.){vec2 qc=q+vec2(.02*sin(uT*.0062832),0.);cl=texture2D(uSky,qc).b*uCl;float sh=texture2D(uSky,qc-vec2(.0009,.0016)).b*uCl;c*=1.-sh*.45;}
vec3 city=mix(edge,core,smoothstep(.45,1.,l))*(l*1.05+l*l*.55)+edge*gl0*gl0*.34+edge*gl0*.15;
c+=city*(1.-cl*.72);c=mix(c,vec3(.14,.17,.23)*(.5+cl*.7)+edge*gl0*.42,cl*.62);
if(D>0.&&space<.5){vec3 dc=texture2D(uDayT,q).rgb;float hi=dot(b,vec3(.34)),lo2=dot(texture2D(uBase,q,2.).rgb,vec3(.34));dc*=clamp((hi+.05)/(lo2+.05),.6,1.6);dc=pow(dc,vec3(1.12))*1.02;float dl=dot(dc,vec3(.3,.5,.2));
 dc=mix(dc,vec3(dl)*vec3(.50,.47,.46),B*.9);vec3 sick=mix(vec3(.30,.01,.02),vec3(.78,.06,.06),clamp(dl*1.5+(g-.5)*.8,0.,1.));dc=mix(dc,sick*(.55+dl*1.15),a*.80);dc+=e*(1.-B)*vec3(.30,.02,.02)*.35;dc+=vec3(1.,.25,.15)*l*A*.35;dc=mix(dc,vec3(.13,.12,.12),l*(1.-A)*.35);dc=mix(dc,vec3(.05,.05,.06),sk.g*.45);
 float cc=texture2D(uSky,q+vec2(.02*sin(uT*.0062832),0.)).b;float ss=texture2D(uSky,q+vec2(.02*sin(uT*.0062832)-.0010,-.0018)).b;cc=smoothstep(.16,1.,cc);ss=smoothstep(.16,1.,ss);dc*=1.-ss*.30;dc=mix(dc,vec3(.93,.95,.98),cc*(.50-.22*a));
 float tw2=D*(1.-D)*4.;c=mix(c,dc,D);c+=vec3(.42,.16,.04)*tw2*.16;}
float o=uPx*.9;float z=d.a;float k=abs(step(.9,look(q+vec2(o/${TW}.,0.)).a)-step(.9,look(q-vec2(o/${TW}.,0.)).a))+abs(step(.9,look(q+vec2(0.,o/${TH}.)).a)-step(.9,look(q-vec2(0.,o/${TH}.)).a));c=mix(c,vec3(1.,.93,.88),clamp(k,0.,1.)*.8);c+=z*.045;
c=c/(1.+max(max(c.r,c.g),c.b)*.12);c*=smoothstep(1.,.975,q.y);
c=mix(bg,c,smoothstep(0.,.022,q.x)*smoothstep(1.,.978,q.x));gl_FragColor=vec4(c,1.);}`;
async function bitmap(u, on) { const r = await fetch(u); if (!r.ok) throw Error(u); const b = await r.blob(); on(); try { return await createImageBitmap(b, { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); } catch { return await createImageBitmap(b); } }
async function loadAll() {
  const maps = ['base.webp', 'light.webp', 'pot.webp', 'id.png', 'sky.webp', 'day.webp'], ics = ['bdna', 'bcure', 'flask', 'plane', 'ship']; let done = 0; const tot = maps.length + ics.length, on = () => { $('#load i').style.width = ++done / tot * 100 + '%'; };
  const [B] = await Promise.all([Promise.all(maps.map(u => bitmap('a/' + u, on))), ...ics.map(async k => { const b = await bitmap(`a/i_${k}.webp`, on), c = document.createElement('canvas'); c.width = c.height = 184; const g = c.getContext('2d'); g.shadowColor = '#000c'; g.shadowBlur = 9; g.shadowOffsetY = 6; g.drawImage(b, 8, 4); pic[k] = c; })]);
  { const b = B[3], c = document.createElement('canvas'); IW = c.width = b.width / 2; IH = c.height = b.height / 2; const g = c.getContext('2d', { willReadFrequently: true }); g.imageSmoothingEnabled = false; g.drawImage(b, 0, 0, IW, IH); const d = g.getImageData(0, 0, IW, IH).data; ID = new Uint8Array(IW * IH); for (let i = 0; i < ID.length; i++) ID[i] = d[i * 4]; }
  gl = cv.getContext('webgl', { antialias: false, alpha: false }); if (gl) setupGL(B); else { pic.base = B[0]; pic.light = B[1]; }
  cv.addEventListener('webglcontextlost', e => { e.preventDefault(); U = null; }); cv.addEventListener('webglcontextrestored', async () => { setupGL(await Promise.all(maps.map(u => bitmap('a/' + u, () => {})))); dirty = true; });
}
function setupGL(B) {
  const P = gl.createProgram(); for (const [k, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]]) { const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(o)); gl.attachShader(P, o); } gl.linkProgram(P); gl.useProgram(P);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); const a = gl.getAttribLocation(P, 'p'); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
  U = {}; for (const k of ['uBase', 'uLight', 'uPot', 'uId', 'uSky', 'uDayT', 'uDay', 'uSun', 'uData', 'uRes', 'uOff', 'uId2', 'uZ', 'uT', 'uPx', 'uEra', 'uCl']) U[k] = gl.getUniformLocation(P, k); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); const cap = gl.getParameter(gl.MAX_TEXTURE_SIZE), weak = (navigator.deviceMemory || 8) < 6;
  B.forEach((b, i) => { const max = weak ? Math.min(cap, 4096) : cap; let s = b; if (b.width > max) { s = document.createElement('canvas'); s.width = max; s.height = Math.round(b.height * max / b.width); const g = s.getContext('2d'); g.imageSmoothingEnabled = i < 3; g.drawImage(b, 0, 0, s.width, s.height); } gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); const f = i && i < 4 ? gl.LUMINANCE : gl.RGB; gl.texImage2D(gl.TEXTURE_2D, 0, f, f, gl.UNSIGNED_BYTE, s); const q = i === 3 ? gl.NEAREST : gl.LINEAR, pot = i !== 3 && !(s.width & (s.width - 1)) && !(s.height & (s.height - 1)); if (pot) { gl.generateMipmap(gl.TEXTURE_2D); const an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an) gl.texParameteri(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, 2); } gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, pot ? gl.LINEAR_MIPMAP_LINEAR : q); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, q); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); if (i === 3) gl.uniform2f(U.uId2, s.width, s.height); b.close?.(); });
  gl.activeTexture(gl.TEXTURE6); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture()); for (const k of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, k, gl.NEAREST); ['uBase', 'uLight', 'uPot', 'uId', 'uSky', 'uDayT', 'uData'].forEach((k, i) => gl.uniform1i(U[k], i)); HD.setup(gl, P); HD.set(!low3()); gl.activeTexture(gl.TEXTURE6);
}
function fit(reset) {
  DPR = Math.min(2, devicePixelRatio || 1); for (const c of [cv, fx]) { c.width = Math.round(W * DPR); c.height = Math.round(H * DPR); }
  low = W < 1000 ? 56 : 70; minZ = Math.min(W / (MAP.W + 16), (H - low - 4) / (MAP.H + 6)); if (reset) V = { x: MAP.W / 2, y: MAP.H / 2, z: minZ }; clampV(); dirty = true;
}
function clampV() { V.z = clamp(V.z, minZ, ZMAX); const hw = W / 2 / V.z, hh = H / 2 / V.z, m = 26, b = low / V.z; V.x = hw * 2 > MAP.W + m * 2 ? MAP.W / 2 : clamp(V.x, hw - m, MAP.W - hw + m); V.y = hh * 2 > MAP.H + b ? MAP.H / 2 + b / 2 : clamp(V.y, hh - m, MAP.H - hh + b); }
const sx = x => (x - V.x) * V.z + W / 2, sy = y => (y - V.y) * V.z + H / 2, wx = x => (x - W / 2) / V.z + V.x, wy = y => (y - H / 2) / V.z + V.y;
function focus(i) { if (V.z > minZ * 1.1) { V.x = C[i].x; V.y = C[i].y; } clampV(); dirty = true; } // the whole world stays in view unless the player has zoomed in
const low3 = () => store.get('gfx') === 'low', modern = () => !(HIST[S?.scen]?.year < 1950);
const TURN = 100; // seconds for the Earth to turn once
function drawMap(now) {
  for (let i = 0; i < NC; i++) { const p = C[i].p, d = S.D[i] / p, f = (S.I[i] + S.D[i]) / p, k = (i + 1) * 4; bits[k] = f > 0 ? Math.max(9, 255 * Math.pow(f, .6)) : 0; bits[k + 1] = d > .999 ? 255 : 250 * Math.pow(d, .8); bits[k + 2] = 255 * S.R[i] / p; bits[k + 3] = i === sel ? 255 : 30 * (S.col?.[i] || 0); }
  if (gl && U) { gl.viewport(0, 0, cv.width, cv.height); gl.activeTexture(gl.TEXTURE6); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 256, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, bits); gl.uniform2f(U.uRes, cv.width, cv.height); gl.uniform2f(U.uOff, V.x, V.y); gl.uniform1f(U.uZ, V.z * DPR); gl.uniform1f(U.uPx, 1 / V.z); gl.uniform1f(U.uCl, 1); { const doy = ((S.day % 365) + 365) % 365; gl.uniform1f(U.uDay, 2); gl.uniform2f(U.uSun, (window.__sun ?? 2.2 - now / 1000 / TURN * 6.28318) % 6.28318, .409 * Math.sin((doy - 80) / 365 * 6.28318)); } gl.uniform1f(U.uEra, HIST[S.scen] ? clamp((1990 - HIST[S.scen].year) / 140, 0, 1) : 0); gl.uniform1f(U.uT, now / 1000 % 1000); gl.drawArrays(gl.TRIANGLES, 0, 3); const doy = ((S.day % 365) + 365) % 365; if (HD.draw({ x: V.x, y: V.y, z: V.z, dpr: DPR, cw: cv.width, ch: cv.height, t: now / 1000 % 1000, era: HIST[S.scen] ? clamp((1990 - HIST[S.scen].year) / 140, 0, 1) : 0, sun: [(window.__sun ?? 2.2 - now / 1000 / TURN * 6.28318) % 6.28318, .409 * Math.sin((doy - 80) / 365 * 6.28318)] })) dirty = true; return; }
  if (gl) return; const g = cv.getContext('2d'); g.setTransform(DPR, 0, 0, DPR, 0, 0); g.fillStyle = '#05080d'; g.fillRect(0, 0, W, H); const r = [sx(-M), sy(-M), TW * V.z, TH * V.z]; g.globalAlpha = .55; g.drawImage(pic.base, ...r); g.globalAlpha = 1; g.globalCompositeOperation = 'lighter'; g.drawImage(pic.light, ...r); g.globalCompositeOperation = 'source-over'; g.setTransform(V.z * DPR, 0, 0, V.z * DPR, (W / 2 - V.x * V.z) * DPR, (H / 2 - V.y * V.z) * DPR); C.forEach((c, i) => { const k = (i + 1) * 4; if (!bits[k] && i !== sel) return; const P = c.path ??= new Path2D(c.d); g.fillStyle = `rgba(190,15,30,${bits[k] / 400})`; g.fill(P); g.fillStyle = `rgba(10,8,10,${bits[k + 1] / 300})`; g.fill(P); if (i === sel) { g.strokeStyle = '#fff'; g.lineWidth = 2 / V.z; g.stroke(P); } });
}
const cityOrd = C.map((c, i) => i).sort((a, b) => C[b].p - C[a].p), cityXY = i => { const [a, b] = CITY.at(i); return [sx(a), sy(b)]; };
// zooming in past the sharpest map goes down into the city that is in front of the player
function enterCity(i) { if (!S || S.start < 0 || CITY.busy || !modern()) return; if (sel >= 0) { sel = -1; card(); } endTip(); snd('tap'); CITY.open(i); }
function nearCity(x, y, r) { let best = -1, m = r; if (S && S.start >= 0 && modern()) for (let i = 0; i < NC; i++) if (CITY.has(i)) { const [a, b] = cityXY(i), d = Math.hypot(a - x, b - y); if (d < m) { m = d; best = i; } } return best; }
const pulses = [], floats = [], orbPos = o => { if (CITY.on) { const k = S.orbs.indexOf(o), n = Math.max(1, Math.floor((H - 200) / 52)); return [($('#cityP')?.offsetLeft || 10) + 34 + Math.floor(k / n) * 54, 140 + k % n * 52]; } return [sx(C[o.i].x) + (o.id * 37) % 24 - 12, sy(C[o.i].y) + (o.id * 53) % 18 - 9]; };
function drawFx(a, frac) {
  const g = fg, put = (k, x, y, s, r = 0) => { g.save(); g.translate(x, y); if (r) g.rotate(r); g.drawImage(pic[k], -s * .55, -s * .55, s * 1.1, s * 1.1); g.restore(); }; g.setTransform(DPR, 0, 0, DPR, 0, 0); g.clearRect(0, 0, W, H); const zs = clamp(.62 + V.z * .3, .8, 1.4), inC = CITY.on;
  if (!inC && V.z > 3.2 && S.start >= 0 && modern()) { g.textAlign = 'left'; g.font = '700 14px Com,sans-serif'; g.lineJoin = 'round'; g.globalAlpha = clamp((V.z - 3.2) / 1.2, 0, 1); const boxes = []; for (const i of cityOrd) if (CITY.has(i)) { const [x, y] = cityXY(i); if (x < -90 || y < -20 || x > W + 20 || y > H + 20) continue; g.lineWidth = 3.5; g.strokeStyle = '#0d0709d0'; g.fillStyle = '#fff'; g.beginPath(); g.arc(x, y, 5, 0, 7); g.stroke(); g.fill(); g.fillStyle = S.D[i] > C[i].p * .5 ? '#6a6260' : S.I[i] > 1 ? '#e0242e' : '#ffb04a'; g.beginPath(); g.arc(x, y, 3, 0, 7); g.fill(); const w = g.measureText(CITY.name(i)).width + 12; if (boxes.some(b => x - 6 < b[2] && x + w > b[0] && y - 10 < b[3] && y + 10 > b[1])) { boxes.push([x - 6, y - 6, x + 6, y + 6]); continue; } boxes.push([x - 6, y - 10, x + w, y + 10]); g.fillStyle = '#fff'; g.strokeText(CITY.name(i), x + 9, y + 5); g.fillText(CITY.name(i), x + 9, y + 5); } g.globalAlpha = 1; }
  if (!inC) for (const q of S.trips) {
    const A = C[q.a], B = C[q.b], u = clamp((q.t + frac) / q.d, 0, 1), dx = B.x - A.x, dy = B.y - A.y, s = Math.sign(dx || 1), b = q.k === 'air' ? .2 : -.14, mx = (A.x + B.x) / 2 + dy * b * s, my = (A.y + B.y) / 2 - dx * b * s, at = v => [sx((1 - v) ** 2 * A.x + 2 * v * (1 - v) * mx + v * v * B.x), sy((1 - v) ** 2 * A.y + 2 * v * (1 - v) * my + v * v * B.y)], p = at(u), p2 = at(Math.min(1, u + .02)), p1 = at(Math.max(0, u - .02)); if (p[0] < -40 || p[1] < -40 || p[0] > W + 40 || p[1] > H + 40) continue;
    if (q.sick) { g.strokeStyle = '#ff5a4e'; g.lineWidth = 1.6; g.lineCap = 'round'; g.setLineDash([2, 5]); g.beginPath(); for (let v = 0; v <= 1.001; v += .1) g.lineTo(...at(u * v)); g.stroke(); g.setLineDash([]); g.fillStyle = '#ff3a3040'; g.beginPath(); g.arc(...p, 13 * zs, 0, 7); g.fill(); }
    g.globalAlpha = q.sick ? 1 : .8; put(q.k === 'air' ? 'plane' : 'ship', ...p, (q.k === 'air' ? 25 : 29) * zs, Math.atan2(p2[1] - p1[1], p2[0] - p1[0]) + Math.PI / 2); g.globalAlpha = 1;
  }
  if (!inC) for (const i of S.labs) { const x = sx(C[i].x), y = sy(C[i].y); g.fillStyle = `rgba(47,208,172,${.16 + Math.sin(a * 2 + i) * .06})`; g.beginPath(); g.arc(x, y, V.z < .6 ? 18 : 25, 0, 7); g.fill(); put('flask', x, y, V.z < .6 ? 32 : 44); }
  for (let k = pulses.length - 1; k >= 0; k--) { const p = pulses[k]; p.t += .02; if (inC && p.t <= 1) continue; if (p.t > 1) { pulses.splice(k, 1); continue; } g.globalAlpha = 1 - p.t; g.strokeStyle = p.c; g.lineWidth = 2.5; g.beginPath(); g.arc(sx(p.x), sy(p.y), 5 + p.t * (p.r || 32), 0, 7); g.stroke(); g.globalAlpha = 1; }
  for (const o of S.orbs) { const [x, y] = orbPos(o); g.globalAlpha = o.t > 9 ? .55 + Math.sin(a * 9) * .3 : 1; put(o.k === 'dna' ? 'bdna' : 'bcure', x, y - 14 + Math.sin(a * 2 + o.id) * 2, Math.min(1, o.t * 4 + .2) * (V.z < .6 ? 36 : 44)); g.globalAlpha = 1; }
  g.textAlign = 'center'; g.font = '800 19px Com,sans-serif'; for (let k = floats.length - 1; k >= 0; k--) { const f = floats[k]; f.t += .018; if (f.t > 1) { floats.splice(k, 1); continue; } g.globalAlpha = 1 - f.t * f.t; g.lineWidth = 4; g.strokeStyle = '#160c0f'; g.fillStyle = f.c; g.strokeText(f.s, f.x, f.y - 20 - f.t * 34); g.fillText(f.s, f.x, f.y - 20 - f.t * 34); g.globalAlpha = 1; }
}

/* ---------- the sharp map ---------- */
// The sharp map: photos of the whole Earth in pieces of 63 map units, 16 pixels for each unit. Only the pieces on screen are loaded, when the player zooms in
const HD = (() => {
  const N = 63, PAD = .5, M0 = -30; let gl = null, P = null, U = {}, have = null, old = null, cap = 26, half = false, busy = 0, on = true; const T = new Map(), wait = [];
  const FS2 = `precision highp float;uniform sampler2D uPot,uSky,uData,tD,tL,tI;uniform vec2 uRes,uOff,uSun,uBox;uniform float uZ,uT,uPx,uEra,uMix,uCl;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+1.),f.x),f.y);}
float fbm(vec2 p){float a=.5,v=0.;for(int i=0;i<5;i++){v+=a*n(p);p=p*2.03+17.;a*=.5;}return v;}
float LAT(float y){return (((((-198.2495*y+570.9429)*y-628.3971)*y+328.2421)*y-223.0107)*y+90.0298);}float DLX(float y){return (((((-1812.2031*y+5921.9250)*y-7248.7470)*y+4504.1482)*y-1522.6607)*y+575.3949);}
float ID(vec2 q){return texture2D(tI,q).r*255.;}vec4 look(float i){return texture2D(uData,vec2((floor(i+.5)+.5)/256.,.5));}
void main(){vec2 s=vec2(gl_FragCoord.x,uRes.y-gl_FragCoord.y);vec2 w=(s-uRes*.5)/uZ+uOff;vec2 q=(w+30.)/vec2(2060.,987.);vec2 tq=(w-uBox)/64.;
vec3 dd=texture2D(tD,tq).rgb;float sh0=texture2D(tL,vec2(tq.x*.5,tq.y)).r,cb=texture2D(tL,vec2(.5+tq.x*.5,tq.y)).r;float wat=smoothstep(.56,.94,cb),rd=smoothstep(.46,.12,cb),land=1.-wat;
float fine=smoothstep(5.,14.,uZ);float gr=h(floor(w*16.));gr=mix(1.,.40+clamp((gr-.40)*2.4,0.,1.5),fine);float gw=texture2D(uSky,q).r;float lit=clamp(sh0*gr*1.15,0.,1.);lit=max(lit,rd*clamp(gw*2.4,.05,1.)*.40);
vec2 g4=tq*1024.-.5,f4=fract(g4),b4=(floor(g4)+.5)/1024.;vec2 d4=vec2(1./1024.,0.);float i0=ID(b4),i1=ID(b4+d4.xy),i2=ID(b4+d4.yx),i3=ID(b4+d4.xx);vec4 d=mix(mix(look(i0),look(i1),f4.x),mix(look(i2),look(i3),f4.x),f4.y);float raw=look(ID(tq)).a;float stage=raw<.9?floor(raw*8.5+.5):0.;
float g=n(w*.9)*.5+n(w*2.7)*.3+n(w*7.)*.2,p=texture2D(uPot,q).r+(g-.5)*.12;
float A=d.r>.002?clamp((p-(1.-d.r*1.06))/.13,0.,1.):0.,B=d.g>.002?clamp((p-(1.-d.g*1.06))/.13,0.,1.):0.;
float la=radians(LAT(q.y)),lo=radians(11.+(q.x-.4996)*DLX(q.y)),el=sin(la)*sin(uSun.y)+cos(la)*cos(uSun.y)*cos(lo-uSun.x);float D=smoothstep(-.09,.12,el);
float I=A*(1.-B)*land,Dd=B*land;float fb=fbm(w*1.3+3.),fl=fbm(w*5.);float pul=.72+.28*sin(uT*2.4-fb*14.);float run=smoothstep(.45,1.,sin(fbm(w*.7)*38.-uT*2.2)*.5+.5);
if(stage>1.5){float ph=h(floor(w*2.2))*6.28,cut=stage>2.5?.55:.25;float k=smoothstep(cut-.06,cut+.06,.5+.5*sin(uT*(1.3+ph*.35)+ph));lit*=mix(1.,k,.85);}
float dg=dot(dd,vec3(.33));vec3 bb=pow(clamp(mix(vec3(dg),dd,.55),0.,1.),vec3(1.25))*1.18;float lum=dot(bb,vec3(.33));
vec3 nc=bb*vec3(.125,.142,.185)+wat*vec3(.004,.014,.034);
vec2 wv=vec2(n(w*9.+uT*.25)-n(w*9.+vec2(.12,0.)+uT*.25),n(w*9.-uT*.2)-n(w*9.+vec2(0.,.12)-uT*.2));float wave=wv.x+wv.y;nc+=wat*vec3(.02,.035,.06)*(wave*1.4);
vec3 warm=mix(vec3(1.,.60,.24),vec3(1.,.44,.12),uEra),hot=mix(vec3(1.,.94,.80),vec3(1.,.70,.36),uEra);float live=1.-max(A*(1.-B),B);
nc+=live*(warm*(gw*gw*.9+gw*.17)+mix(warm,hot,smoothstep(.12,.6,lit))*lit*(1.9+.12*sin(uT*3.+gr*6.3))+warm*rd*.13*(1.-uEra*.8));nc=mix(nc,nc*vec3(.75,1.08,1.05)+vec3(.0,.02,.02)*gw,d.b*live);
vec3 rn=mix(nc,vec3(lum)*vec3(.24,.032,.040),.74);rn+=vec3(.24,.012,.02)*smoothstep(.35,.8,fb*.65+fl*.45)*.36;
rn+=vec3(1.,.10,.06)*rd*(.20+run*.85)*pul+vec3(1.,.07,.045)*gw*(.42+gw*1.1)*pul+mix(vec3(1.,.16,.08),vec3(1.,.72,.50),smoothstep(.2,.7,lit))*lit*1.9;nc=mix(nc,rn,I);
float cell=h(floor(w*7.));vec2 cp=fract(w*7.)-.5;float fire=step(.90,cell)*smoothstep(.12,.45,gw)*exp(-dot(cp,cp)*34.)*(.6+.4*sin(uT*9.+cell*40.));float smk=smoothstep(.45,.75,fbm(w*2.2-vec2(uT*.05,uT*.03)))*smoothstep(.05,.4,gw);
vec3 dn=vec3(lum)*vec3(.115,.112,.120);dn+=vec3(1.,.42,.10)*fire*1.5;dn=mix(dn,vec3(.075,.068,.07),smk*.8);nc=mix(nc,dn,Dd);
vec3 dc=dd*1.02;float sp=pow(clamp(.5+wave*2.4,0.,1.),7.);dc+=wat*(vec3(.10,.14,.16)*wave*.9+vec3(1.,.95,.82)*sp*.13*smoothstep(.2,1.,el)*(.35+.65*fbm(w*.6)));
dc=mix(dc,vec3(.66,.64,.61),clamp(lit*1.2,0.,1.)*live*.55*land);dc=mix(dc,vec3(.80,.76,.66),rd*live*.26);
float dl=dot(dc,vec3(.3,.5,.2));vec3 rdv=mix(dc,mix(vec3(.12,.004,.012),vec3(.74,.085,.075),clamp(dl*1.5-.05,0.,1.)),.76);rdv=mix(rdv,vec3(.70,.02,.03),rd*(.35+run*.5));rdv+=vec3(.75,.03,.02)*gw*.45*pul+vec3(1.,.42,.28)*lit*.7;dc=mix(dc,rdv,I);
vec3 dd2=vec3(dl)*vec3(.46,.44,.43);dd2=mix(dd2,vec3(.07,.065,.065),smk*.8);dd2+=vec3(1.,.42,.10)*fire*1.2;dc=mix(dc,dd2,Dd);
vec2 cq=q+vec2(.02*sin(uT*.0062832),0.);float cr=(fbm(w*1.1+5.)-.5)*.55+(fbm(w*3.1)-.5)*.16;float k0=texture2D(uSky,cq).b,k1=texture2D(uSky,cq-vec2(.0011,.0019)).b;
float cc=smoothstep(.34,.95,k0+cr*smoothstep(.02,.25,k0))*uCl,cs=smoothstep(.34,.95,k1+cr*smoothstep(.02,.25,k1))*uCl;
dc*=1.-cs*.42;dc=mix(dc,vec3(.95,.965,.99)*(.80+.25*fbm(w*3.+.3)),cc*.80);nc*=1.-cs*.25;nc=mix(nc,vec3(.10,.125,.175)*(.6+.6*fbm(w*3.))+warm*gw*live*.25+vec3(.8,.06,.04)*gw*I*.35,cc*.62);
vec3 c=mix(nc,dc,D);float tw=D*(1.-D)*4.;c+=vec3(.42,.17,.05)*tw*.14;
float o=max(uPx*.8,.05)/64.;float me=floor(ID(tq)+.5);float e=step(.5,abs(ID(tq+vec2(o,0.))-ID(tq-vec2(o,0.))))+step(.5,abs(ID(tq+vec2(0.,o))-ID(tq-vec2(0.,o))));c=mix(c,vec3(1.,.95,.88),clamp(e,0.,1.)*land*mix(.30,.42,D));
float o2=uPx*1.1/64.;float z=step(.9,raw)*land;float k=abs(step(.9,look(ID(tq+vec2(o2,0.))).a)-step(.9,look(ID(tq-vec2(o2,0.))).a))+abs(step(.9,look(ID(tq+vec2(0.,o2))).a)-step(.9,look(ID(tq-vec2(0.,o2))).a));c=mix(c,vec3(1.,.93,.88),clamp(k,0.,1.)*.85*max(land,.35));c+=z*.045;
c=c/(1.+max(max(c.r,c.g),c.b)*.10);gl_FragColor=vec4(c,uMix);}`;
  function setup(g, main) {
    gl = g; old = main; for (const t of T.values()) t.st = 0; T.clear(); wait.length = 0; busy = 0; const weak = (navigator.deviceMemory || 8) < 6; cap = weak ? 14 : 28; half = weak;
    P = gl.createProgram(); gl.bindAttribLocation(P, gl.getAttribLocation(main, 'p'), 'p');
    for (const [k, s] of [[gl.VERTEX_SHADER, 'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'], [gl.FRAGMENT_SHADER, FS2]]) { const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS) && !gl.isContextLost()) { console.error(gl.getShaderInfoLog(o)); P = null; return; } gl.attachShader(P, o); }
    gl.linkProgram(P); if (!gl.getProgramParameter(P, gl.LINK_STATUS)) { P = null; return; } gl.useProgram(P);
    for (const k of ['uPot', 'uSky', 'uData', 'tD', 'tL', 'tI', 'uRes', 'uOff', 'uSun', 'uBox', 'uZ', 'uT', 'uPx', 'uEra', 'uMix', 'uCl']) U[k] = gl.getUniformLocation(P, k);
    [['uPot', 2], ['uSky', 4], ['uData', 6], ['tD', 7], ['tL', 1], ['tI', 5]].forEach(([k, i]) => gl.uniform1i(U[k], i)); gl.useProgram(main);
  }
  const tex = (b, f, near) => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, f, f, gl.UNSIGNED_BYTE, b); if (!near) gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, near ? gl.NEAREST : gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, near ? gl.NEAREST : gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; };
  const small = (b, w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; c.getContext('2d').drawImage(b, 0, 0, w, h); return c; };
  async function pull(t) {
    busy++; try { const k = 'a/hd/' + t.i + '_' + t.j; t.b = await Promise.all([k + 'd.webp', k + 'l.webp', k + 'i.png'].map(async u => { const r = await fetch(u); if (!r.ok) throw Error(u); return createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); })); t.st = 2; } catch { t.st = -1; t.bad = performance.now(); } busy--; dirty = true;
  }
  // returns true while pieces are still coming in, so the map keeps drawing
  function draw(c) {
    if (!P || !have || !on) return false; const px = c.z * c.dpr, a = Math.min(1, Math.max(0, (px - 5) / 2.5)); if (a <= 0) return false; const w = c.cw / px / 2, h = c.ch / px / 2, i0 = Math.floor((c.x - w - M0) / N), i1 = Math.floor((c.x + w - M0) / N), j0 = Math.floor((c.y - h - M0) / N), j1 = Math.floor((c.y + h - M0) / N), now = performance.now(), list = []; let up = 0, more = false;
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) { const k = i + '_' + j; if (!have.has(k)) continue; let t = T.get(k); if (!t) T.set(k, t = { i, j, st: 0 }); if (t.st === -1 && now - t.bad > 4000) t.st = 0; t.use = now; t.q = Math.hypot(M0 + (i + .5) * N - c.x, M0 + (j + .5) * N - c.y); list.push(t); }
    list.sort((p, q) => p.q - q.q); for (const t of list) { if (t.st === 0 && busy < 3) { t.st = 1; pull(t); } if (t.st !== 3) more = true; }
    for (const t of list) if (t.st === 2 && !up) { up = 1; let [d, l, m] = t.b; t.b = null; gl.activeTexture(gl.TEXTURE7); const D = half ? small(d, 512, 512) : d, L2 = half ? small(l, 1024, 512) : l; t.t = [tex(D, gl.RGB), tex(L2, gl.LUMINANCE), tex(m, gl.LUMINANCE, true)]; [d, l, m].forEach(b => b.close?.()); t.st = 3; t.at = now; more = true; }
    const ready = list.filter(t => t.st === 3); if (T.size > cap) for (const [k, t] of [...T].sort((p, q) => p[1].use - q[1].use)) { if (T.size <= cap) break; if (t.use === now || t.st === 1 || t.st === 2) continue; t.t?.forEach(x => gl.deleteTexture(x)); T.delete(k); }
    if (!ready.length) return more; gl.useProgram(P); gl.uniform2f(U.uRes, c.cw, c.ch); gl.uniform2f(U.uOff, c.x, c.y); gl.uniform1f(U.uZ, px); gl.uniform1f(U.uT, c.t); gl.uniform1f(U.uPx, 1 / c.z); gl.uniform1f(U.uEra, c.era); gl.uniform1f(U.uCl, 1); gl.uniform2f(U.uSun, c.sun[0], c.sun[1]);
    const keep = [1, 5].map(u => { gl.activeTexture(gl.TEXTURE0 + u); return gl.getParameter(gl.TEXTURE_BINDING_2D); }); gl.enable(gl.SCISSOR_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    for (const t of ready) { const X = M0 + t.i * N, Y = M0 + t.j * N, x0 = Math.round((X - c.x) * px + c.cw / 2), x1 = Math.round((X + N - c.x) * px + c.cw / 2), y0 = Math.round((Y - c.y) * px + c.ch / 2), y1 = Math.round((Y + N - c.y) * px + c.ch / 2), f = Math.min(1, (now - t.at) / 350); if (f < 1) more = true; gl.scissor(x0, c.ch - y1, x1 - x0, y1 - y0); gl.uniform2f(U.uBox, X - PAD, Y - PAD); gl.uniform1f(U.uMix, a * f); [[7, 0], [1, 1], [5, 2]].forEach(([u, q]) => { gl.activeTexture(gl.TEXTURE0 + u); gl.bindTexture(gl.TEXTURE_2D, t.t[q]); }); gl.drawArrays(gl.TRIANGLES, 0, 3); }
    gl.disable(gl.SCISSOR_TEST); gl.disable(gl.BLEND); [1, 5].forEach((u, q) => { gl.activeTexture(gl.TEXTURE0 + u); gl.bindTexture(gl.TEXTURE_2D, keep[q]); }); gl.useProgram(old); return more;
  }
  const index = fetch('a/hd/index.json').then(r => r.json()).then(l => { have = new Set(l); dirty = true; }).catch(() => {});
  return { setup, draw, index, set: v => { on = v; }, get ready() { return !!P && !!have && on; }, stat: () => [...T.values()].map(t => t.st) };
})();

/* ---------- the city view ---------- */
// The city view: real streets, parks, hills and houses of one city for each country, from OpenStreetMap, drawn in 3D. The lights follow the real numbers of the country in the game
const CITY = (() => {
  const GR = 2200, BR = 1500, NK = 128; let el = null, gl = null, P = {}, st = null, list = null, busy = false, token = 0, lite = false; const cam = { x: 0, y: 0, d: 1500, yaw: .5, p: .8, want: 1500 };
  const load = fetch('a/city/index.json').then(r => r.json()).then(l => { list = l; dirty = true; }).catch(() => {});
  const COM = `precision highp float;uniform float uT,uD,uCol;uniform vec4 uS;uniform vec3 uCam,uFog,uSunV;uniform vec2 uC;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+1.),f.x),f.y);}
vec3 sick(float r){float d=smoothstep(uS.x+.004,uS.x-.004,r)*step(.0001,uS.x),i=smoothstep(uS.y+.004,uS.y-.004,r)*step(.0000001,uS.y)*(1.-d),c=smoothstep(uS.z+.004,uS.z-.004,r)*step(.0001,uS.z-uS.y)*(1.-d)*(1.-i);return vec3(i,d,c);}
float black(vec2 p){if(uCol<1.5)return 1.;float ph=h(floor(p/170.))*6.28;float cut=uCol>2.5?.55:.25;return mix(1.,smoothstep(cut-.05,cut+.05,.5+.5*sin(uT*(1.1+ph*.3)+ph)),.9);}
vec3 fog(vec3 c,vec3 w){float d=distance(w,uCam);float f=1.-exp(-pow(d/5200.,2.));f=max(f,smoothstep(1500.,2150.,length(w.xz)));return mix(c,uFog,clamp(f,0.,1.));}`;
  const VG = `attribute vec3 p;attribute vec3 q;attribute vec2 t;uniform mat4 uM;varying vec3 w,nn;varying vec2 u;void main(){w=p;nn=q;u=t;gl_Position=uM*vec4(p,1.);}`;
  const FG = COM + `uniform sampler2D g1,g2,gk;varying vec3 w,nn;varying vec2 u;void main(){vec3 a=texture2D(g1,u).rgb;float e=texture2D(g2,u).r;vec3 s=sick(texture2D(gk,u).r);vec3 N=normalize(nn);float L=clamp(dot(N,uSunV),0.,1.);float wat=smoothstep(.10,.22,a.b-a.r);
vec3 dc=a*(vec3(.30,.33,.40)+vec3(.92,.86,.76)*L);dc=mix(dc,dc*vec3(.78,.26,.22)+vec3(.05,0.,0.),s.x*.62*(1.-wat));dc=mix(dc,vec3(dot(dc,vec3(.33)))*.45,s.y*(1.-wat*.6));
vec3 nc=a*vec3(.105,.125,.19)*(.55+.7*clamp(N.y,0.,1.));float e2=e*e;vec3 l=vec3(1.,.60,.25)*e*.72+vec3(1.,.86,.62)*e2*.75;l=mix(l,(vec3(1.,.09,.05)*e*1.05+vec3(1.,.42,.26)*e2*.6)*(.86+.14*sin(uT*2.+w.x*.02)),s.x);l*=(1.-s.y)*black(w.xz);nc=mix(nc,vec3(dot(nc,vec3(.33)))*.6,s.y);nc+=l+s.x*vec3(.11,.007,.009)*(.4+n(w.xz/40.))*(1.-wat);nc+=wat*vec3(.008,.02,.04)*(.6+.8*n(w.xz/9.+uT*.5));
gl_FragColor=vec4(fog(mix(nc,dc,uD),w),1.);}`;
  const VB = `attribute vec3 p;attribute vec2 t;attribute vec3 q;attribute vec3 d;uniform mat4 uM;varying vec3 w,nn,dd;varying vec2 u;varying float r2;void main(){w=p/16.;nn=q;u=t/32.;dd=vec3(d.x*255./256.,d.y*255.,d.z);gl_Position=uM*vec4(w,1.);}`;
  const FB = dx => (dx ? '#extension GL_OES_standard_derivatives : enable\n' : '') + COM + `varying vec3 w,nn,dd;varying vec2 u;void main(){float r=dd.x,ht=dd.y;vec3 s=sick(dd.z);float roof=step(.5,nn.y);vec3 pal=mix(mix(vec3(.80,.76,.70),vec3(.86,.80,.68),step(.4,r)),mix(vec3(.72,.70,.68),vec3(.78,.62,.50),step(.85,r)),step(.7,r));float L=clamp(dot(nn,uSunV),0.,1.);
vec2 q=u/vec2(3.3,3.1),id=floor(q),f=fract(q);float px=${dx ? 'length(fwidth(q))' : 'distance(w,uCam)*.0016'};float far=smoothstep(.45,1.3,px);float win=step(.22,f.x)*step(f.x,.74)*step(.28,f.y)*step(f.y,.80)*step(1.,id.y)*step(u.y,ht-.8)*(1.-roof);win=mix(win,.26*(1.-roof),far);float on=step(h(id+r*71.),.28+.24*r);on=mix(on,.38,far);float ao=(1.-roof)*mix(.45,1.,smoothstep(0.,9.,u.y))+roof;
vec3 b=pal*(roof>.5?mix(vec3(.93),vec3(.95,.62,.48),step(.72,r)):vec3(1.));b*=.94+.12*h(floor(u*.7)+r);if(roof>.5){float un=step(.965,h(floor(u/4.)+r*9.))*(1.-far);b=mix(b,vec3(.55,.56,.58),un*.35);}
vec3 dc=b*(vec3(.30,.34,.42)+vec3(.90,.84,.73)*L)*ao;dc=mix(dc,vec3(.10,.13,.17),win*.8);dc=mix(dc,dc*vec3(.80,.22,.20)+vec3(.05,0.,0.),s.x*.66);dc+=s.x*win*on*vec3(.9,.06,.04)*.5;dc=mix(dc,vec3(dot(dc,vec3(.33)))*vec3(.42,.40,.40),s.y);dc=mix(dc,dc*vec3(.82,1.05,1.02),s.z);
vec3 nc=pal*vec3(.20,.24,.36)*(.34+.9*max(nn.y,.35*(.5+nn.x*.5)))*ao;float bk=black(w.xz);float low=exp(-max(u.y,0.)/5.);nc+=(1.-roof)*pal*vec3(.34,.17,.065)*low*.95*(1.-s.x)*(1.-s.y)*bk;
vec3 wl=mix(vec3(1.,.66,.30),vec3(1.,.90,.72),h(id*1.7+r))*(.7+.9*h(id+3.));wl=mix(wl,vec3(.45,1.,.90)*(.7+.5*h(id+3.)),s.z*.75);float gone=step(h(id+9.+r),.35);vec3 rl=vec3(1.,.085,.045)*(1.1+.5*sin(uT*2.+r*40.));float o=mix(on,on*(1.-gone*.5)+.08,s.x)*(1.-s.y);nc=mix(nc,nc*.55,s.y);nc+=win*o*mix(wl,rl,s.x)*mix(1.45,3.4,far)*mix(bk,1.,.12);nc+=s.x*((1.-roof)*exp(-max(u.y,0.)/6.)*vec3(.70,.04,.03)+roof*vec3(.20,.014,.016));
float fr=step(.985,r)*s.y;vec3 fc=vec3(1.,.36,.07)*(roof*1.3+win*2.)*(.7+.3*sin(uT*9.+r*99.));nc+=fr*fc;dc+=fr*fc*.7;gl_FragColor=vec4(fog(mix(nc,dc,uD),w),1.);}`;
  const VQ = `attribute vec2 p;varying vec2 u;void main(){u=p*.5+.5;gl_Position=vec4(p,0.,1.);}`, FQ = `precision mediump float;uniform sampler2D t;uniform vec2 s;uniform float k;varying vec2 u;void main(){vec3 c=vec3(0.);if(k<.5){for(int x=0;x<2;x++)for(int y=0;y<2;y++)c+=texture2D(t,u+(vec2(float(x),float(y))-.5)*s).rgb*.25;float m=max(c.r,max(c.g,c.b));c*=smoothstep(.55,1.,m);}else if(k<1.5){c=texture2D(t,u).rgb*.2;c+=(texture2D(t,u+s*1.4).rgb+texture2D(t,u-s*1.4).rgb)*.19;c+=(texture2D(t,u+s*3.3).rgb+texture2D(t,u-s*3.3).rgb)*.13;c+=(texture2D(t,u+s*5.2).rgb+texture2D(t,u-s*5.2).rgb)*.08;}else c=texture2D(t,u).rgb*s.x;gl_FragColor=vec4(c,1.);}`;
  function prog(v, f, at) { const p = gl.createProgram(); at.forEach((a, i) => gl.bindAttribLocation(p, i, a)); for (const [k, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(k); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS) && !gl.isContextLost()) throw Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } gl.linkProgram(p); const u = {}; for (let i = 0, k = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < k; i++) { const a = gl.getActiveUniform(p, i); u[a.name] = gl.getUniformLocation(p, a.name); } return { p, u }; }
  function start() {
    el = document.createElement('canvas'); el.id = 'cityc'; $('#map').after(el); gl = el.getContext('webgl', { antialias: true, alpha: false, powerPreference: 'high-performance' }); if (!gl) throw Error('webgl');
    el.addEventListener('webglcontextlost', e => { e.preventDefault(); gl = null; if (st) close(true); el?.remove(); el = null; }); const dx = gl.getExtension('OES_standard_derivatives'); P = { g: prog(VG, FG, ['p', 'q', 't']), b: prog(VB, FB(!!dx), ['p', 't', 'q', 'd']), q: prog(VQ, FQ, ['p']) }; P.quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, P.quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); P.fb = null;
  }
  // ear clipping, enough for the outlines of houses
  function ears(q) { const n = q.length / 2, V = [...Array(n).keys()], o = []; let g = 0; const ar = (a, b, c) => (q[b * 2] - q[a * 2]) * (q[c * 2 + 1] - q[a * 2 + 1]) - (q[c * 2] - q[a * 2]) * (q[b * 2 + 1] - q[a * 2 + 1]); let s = 0; for (let i = 0; i < n; i++) { const j = (i + 1) % n; s += q[i * 2] * q[j * 2 + 1] - q[j * 2] * q[i * 2 + 1]; } const sg = s > 0 ? 1 : -1;
    while (V.length > 3 && g < V.length) { const m = V.length; let ok = false; for (let i = 0; i < m; i++) { const a = V[(i + m - 1) % m], b = V[i], c = V[(i + 1) % m]; if (ar(a, b, c) * sg <= 0) continue; let inside = false; for (const k of V) if (k !== a && k !== b && k !== c && ar(a, b, k) * sg >= 0 && ar(b, c, k) * sg >= 0 && ar(c, a, k) * sg >= 0) { inside = true; break; } if (inside) continue; o.push(a, b, c); V.splice(i, 1); ok = true; break; } if (!ok) { o.push(V[0], V[1], V[2]); V.splice(1, 1); } } if (V.length === 3) o.push(...V); return o; }
  const rest = () => new Promise(r => setTimeout(r));
  async function build(i, my) {
    const code = C[i].i, r = await fetch(`a/city/${code}.bin`); if (!r.ok) throw Error(code); const B = new Uint8Array(await new Response(r.body.pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()); if (my !== token) return null; let o = 0; const z = () => { let v = 0, s = 0, b; do { b = B[o++]; v |= (b & 127) << s; s += 7; } while (b & 128); return (v >>> 1) ^ -(v & 1); };
    const nb = z(), med = z(), hs = []; let x = 0, y = 0; for (let k = 0; k < nb; k++) { const n = z(), h = z(), m = z(), q = new Float32Array(n * 2); for (let j = 0; j < n; j++) { q[j * 2] = (x += z()) / 2; q[j * 2 + 1] = (y += z()) / 2; } hs.push([h, m, q]); }
    const line = (f, k) => { const n = f, q = new Float32Array(n * 2); for (let j = 0; j < n; j++) { q[j * 2] = (x += z()) / k; q[j * 2 + 1] = (y += z()) / k; } return q; }; x = y = 0; const R = []; for (let k = z(); k > 0; k--) { const n = z(), c = z(); R.push([c, line(n, 1)]); } x = y = 0; const G = []; for (let k = z(); k > 0; k--) { const t = z(), m = z(), rs = []; for (let j = 0; j < m; j++) rs.push(line(z(), 1)); G.push([t, rs]); }
    const HN = 97, H = new Float32Array(HN * HN); for (let k = 0, v = 0; k < H.length; k++) H[k] = (v += z()) / 2; const hg = (a, b) => { const u = Math.min(HN - 1.001, Math.max(0, (a + GR) / (2 * GR) * (HN - 1))), w = Math.min(HN - 1.001, Math.max(0, (b + GR) / (2 * GR) * (HN - 1))), c = u | 0, d = w | 0, e = u - c, f = w - d; return (H[d * HN + c] * (1 - e) + H[d * HN + c + 1] * e) * (1 - f) + (H[(d + 1) * HN + c] * (1 - e) + H[(d + 1) * HN + c + 1] * e) * f; };
    await rest(); if (my !== token) return null; let sd = 1 + i * 977; const rn = () => (sd = sd * 16807 % 2147483647) / 2147483647;
    // where it starts and how it spreads: patches around one place
    const NG = []; for (let k = 0; k < 4096; k++) NG.push(rn()); const no = (a, b) => { const c = Math.floor(a), d = Math.floor(b), e = a - c, f = b - d, g = (p, q) => NG[(p & 63) + (q & 63) * 64], s = v => v * v * (3 - 2 * v); return (g(c, d) * (1 - s(e)) + g(c + 1, d) * s(e)) * (1 - s(f)) + (g(c, d + 1) * (1 - s(e)) + g(c + 1, d + 1) * s(e)) * s(f); };
    const fx0 = (rn() - .5) * 1400, fy0 = (rn() - .5) * 1400, field = (a, b) => Math.hypot(a - fx0, b - fy0) / 2600 + (no(a / 210 + 30, b / 210 + 30) - .5) * .75 + (no(a / 70 + 9, b / 70 + 40) - .5) * .32;
    const mid = hs.map(([, , q]) => { let a = 0, b = 0; for (let j = 0; j < q.length; j += 2) { a += q[j]; b += q[j + 1]; } return [a * 2 / q.length, b * 2 / q.length]; }), kv = mid.map(([a, b]) => field(a, b) + (rn() - .5) * .045), srt = Float32Array.from(kv).sort(), cdf = v => { let a = 0, b = srt.length; while (a < b) { const m = a + b >> 1; if (srt[m] < v) a = m + 1; else b = m; } return a / Math.max(1, srt.length); };
    const kt = new Uint8Array(NK * NK); for (let b = 0; b < NK; b++) for (let a = 0; a < NK; a++) kt[b * NK + a] = Math.min(255, 1 + 254 * cdf(field((a + .5) / NK * 2 * GR - GR, (b + .5) / NK * 2 * GR - GR)));
    // the ground
    const S0 = lite ? 2048 : Math.min(4096, gl.getParameter(gl.MAX_TEXTURE_SIZE)), K = S0 / (2 * GR), cx = v => (v + GR) * K, mk = () => { const c = document.createElement('canvas'); c.width = c.height = S0; const g = c.getContext('2d'); g.lineCap = g.lineJoin = 'round'; return [c, g]; }, [c1, g1] = mk(); g1.fillStyle = '#8f877b'; g1.fillRect(0, 0, S0, S0); const ring = (g, q) => { for (let j = 0; j < q.length; j += 2) j ? g.lineTo(cx(q[j]), cx(q[j + 1])) : g.moveTo(cx(q[0]), cx(q[1])); g.closePath(); }, FC = ['#56703a', '#5f9a55', '#c2ab7a', '#3b6f94'];
    G.sort((a, b) => a[0] - b[0]); for (const [t, rs] of G) { g1.beginPath(); rs.forEach(q => ring(g1, q)); g1.fillStyle = FC[t]; g1.fill('evenodd'); if (t === 0) { g1.save(); g1.clip('evenodd'); const q = rs[0]; let a = 1e9, b = -1e9, c = 1e9, d = -1e9; for (let j = 0; j < q.length; j += 2) { a = Math.min(a, q[j]); b = Math.max(b, q[j]); c = Math.min(c, q[j + 1]); d = Math.max(d, q[j + 1]); } a = Math.max(a, -GR); b = Math.min(b, GR); c = Math.max(c, -GR); d = Math.min(d, GR); const n = Math.min(5000, (b - a) * (d - c) / 90); for (let j = 0; j < n; j++) { g1.fillStyle = ['#3f5a28', '#4d6b31', '#2f471f', '#66793f'][rn() * 4 | 0]; const e = (1.4 + rn() * 2.4) * K, X = cx(a + rn() * (b - a)), Y = cx(c + rn() * (d - c)); g1.fillRect(X - e, Y - e, e * 2, e * 2); } g1.restore(); } }
    await rest(); if (my !== token) return null; const WD = [16, 15, 13, 11, 9, 6, 3.5, 2, 2.5], pl = (g, q) => { g.beginPath(); for (let j = 0; j < q.length; j += 2) j ? g.lineTo(cx(q[j]), cx(q[j + 1])) : g.moveTo(cx(q[0]), cx(q[1])); g.stroke(); };
    g1.fillStyle = 'rgba(0,0,0,.34)'; hs.forEach(([h, m, q]) => { const k = Math.min(40, h || 9) * .6; g1.beginPath(); for (const s of [.5, 1]) { for (let j = 0; j < q.length; j += 2) { const X = cx(q[j] + k * s * .8), Y = cx(q[j + 1] - k * s * .6); j ? g1.lineTo(X, Y) : g1.moveTo(X, Y); } g1.closePath(); } g1.fill(); });
    for (const [c, q] of R) { g1.lineWidth = Math.max(1, WD[c] * K); g1.strokeStyle = WD[c] > 8 ? '#55565a' : '#6b6a69'; pl(g1, q); } await rest(); if (my !== token) return null;
    const [c2, g2] = mk(); g2.fillStyle = '#000'; g2.fillRect(0, 0, S0, S0); g2.globalCompositeOperation = 'lighter'; const dot = [document.createElement('canvas'), document.createElement('canvas')]; dot.forEach((c, k) => { c.width = c.height = 32; const g = c.getContext('2d'), w = g.createRadialGradient(16, 16, 0, 16, 16, 16); w.addColorStop(0, k ? 'rgba(255,255,255,.80)' : 'rgba(255,255,255,.52)'); w.addColorStop(1, 'rgba(255,255,255,0)'); g.fillStyle = w; g.fillRect(0, 0, 32, 32); });
    for (const [c, q] of R) { const w = WD[c]; if (w < 3) continue; const big = w > 8 ? 1 : 0; g2.lineWidth = w * 2.4 * K; g2.strokeStyle = big ? 'rgba(255,255,255,.08)' : 'rgba(255,255,255,.045)'; pl(g2, q); g2.lineWidth = Math.max(1, w * K); g2.strokeStyle = big ? 'rgba(255,255,255,.26)' : 'rgba(255,255,255,.13)'; pl(g2, q); let L0 = 0; const st0 = big ? 24 : 32, e = (big ? 9 : 6) * K * 1.3; for (let j = 2; j < q.length; j += 2) { const a = q[j - 2], b = q[j - 1], u = q[j] - a, v = q[j + 1] - b, l = Math.hypot(u, v); for (let s = st0 - L0 % st0; s < l; s += st0) g2.drawImage(dot[big], cx(a + u * s / l) - e, cx(b + v * s / l) - e, e * 2, e * 2); L0 += l; } }
    await rest(); if (my !== token) return null;
    // the houses: 20 bytes for each corner
    const F = med ? clamp(med / 10, .55, 2.2) : [.55, .8, 1.05][C[i].w ?? 1] ?? .8; let nv = 0; const tri = hs.map(([, , q]) => { const t = ears(q); nv += q.length / 2 * 6 + t.length; return t; }); await rest(); const ab = new ArrayBuffer(nv * 20), I = new Int16Array(ab), U8 = new Uint8Array(ab), I8 = new Int8Array(ab), U16 = new Uint16Array(ab); let v = 0;
    const put = (X, Y, Z, u, w, nx, ny, nz, r0, h, k) => { const a = v * 10, b = v * 20; I[a] = X * 16; I[a + 1] = clamp(Y * 16, -32000, 32000); I[a + 2] = Z * 16; I[a + 3] = clamp(u * 32, -32000, 32000); I[a + 4] = clamp(w * 32, -32000, 32000); I8[b + 10] = nx * 127; I8[b + 11] = ny * 127; I8[b + 12] = nz * 127; U8[b + 14] = r0 * 255; U8[b + 15] = Math.min(255, h); U16[a + 8] = k; v++; };
    hs.forEach(([h, m, q], j) => { const n = q.length / 2, r0 = rn(); let g = 1e9, A = 0; for (let k = 0; k < n; k++) { const e = (k + 1) % n; g = Math.min(g, hg(q[k * 2], q[k * 2 + 1])); A += q[k * 2] * q[e * 2 + 1] - q[e * 2] * q[k * 2 + 1]; } const ar = Math.abs(A) / 2; if (!h) h = Math.max(3.2, F * (ar < 60 ? 3.5 + r0 * 1.5 : ar < 140 ? 5 + r0 * 5 : ar < 420 ? 8 + r0 * r0 * 13 : 9 + r0 * r0 * 16)); const t = g + h, bs = g - 4 + m, k = Math.min(65535, Math.max(1, Math.round(cdf(kv[j]) * 65535))), dir = A < 0 ? 1 : -1; let run = r0 * 50;
      for (let a = 0; a < n; a++) { const b = (a + 1) % n, X = q[a * 2], Z = q[a * 2 + 1], X2 = q[b * 2], Z2 = q[b * 2 + 1], l = Math.hypot(X2 - X, Z2 - Z); if (!l) { for (let s = 0; s < 6; s++) put(X, bs, Z, 0, 0, 0, 1, 0, r0, h, k); continue; } const nx = -(Z2 - Z) / l * dir, nz = (X2 - X) / l * dir, c = [[X, bs, Z, run, bs - g], [X2, bs, Z2, run + l, bs - g], [X2, t, Z2, run + l, h], [X, t, Z, run, h]]; for (const s of [0, 2, 1, 0, 3, 2]) put(...c[s], nx, 0, nz, r0, h, k); run += l; }
      for (const s of tri[j]) put(q[s * 2], t, q[s * 2 + 1], q[s * 2] % 900, q[s * 2 + 1] % 900, 0, 1, 0, r0, h, k); });
    // the hills
    const gv = new Float32Array(HN * HN * 8), gi = new Uint16Array((HN - 1) * (HN - 1) * 6), sp = 2 * GR / (HN - 1); for (let b = 0, k = 0; b < HN; b++) for (let a = 0; a < HN; a++) { const h0 = (p, q) => H[Math.min(HN - 1, Math.max(0, q)) * HN + Math.min(HN - 1, Math.max(0, p))], nx = (h0(a - 1, b) - h0(a + 1, b)) / (2 * sp), nz = (h0(a, b - 1) - h0(a, b + 1)) / (2 * sp), l = Math.hypot(nx, 1, nz); gv.set([a * sp - GR, H[b * HN + a], b * sp - GR, nx / l, 1 / l, nz / l, a / (HN - 1), b / (HN - 1)], k); k += 8; } for (let b = 0, k = 0; b < HN - 1; b++) for (let a = 0; a < HN - 1; a++) { const q = b * HN + a; gi.set([q, q + HN, q + 1, q + 1, q + HN, q + HN + 1], k); k += 6; }
    if (my !== token || !gl) return null; const buf = (t, d) => { const b = gl.createBuffer(); gl.bindBuffer(t, b); gl.bufferData(t, d, gl.STATIC_DRAW); return b; }, tx = (u, s, f) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + u); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); if (s instanceof Uint8Array) gl.texImage2D(gl.TEXTURE_2D, 0, f, NK, NK, 0, f, gl.UNSIGNED_BYTE, s); else gl.texImage2D(gl.TEXTURE_2D, 0, f, f, gl.UNSIGNED_BYTE, s); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, s instanceof Uint8Array ? gl.LINEAR : gl.LINEAR_MIPMAP_LINEAR); for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE); const an = gl.getExtension('EXT_texture_filter_anisotropic'); if (an) gl.texParameteri(gl.TEXTURE_2D, an.TEXTURE_MAX_ANISOTROPY_EXT, lite ? 2 : 6); return t; };
    const s = { i, nv, nb, hg, vb: buf(gl.ARRAY_BUFFER, U8), gb: buf(gl.ARRAY_BUFFER, gv), ib: buf(gl.ELEMENT_ARRAY_BUFFER, gi), ni: gi.length, t: [tx(0, c1, gl.RGB), tx(1, c2, gl.LUMINANCE), tx(2, kt, gl.LUMINANCE)], S: null, at: performance.now() }; c1.width = c2.width = 1; return s;
  }
  function drop() { if (st && gl) { [st.vb, st.gb, st.ib].forEach(b => gl.deleteBuffer(b)); st.t.forEach(t => gl.deleteTexture(t)); } st = null; }
  const nums = i => { const p = C[i].p, d = S.D[i] / p, f = S.I[i] / p, r = S.R[i] / p, one = 1.2 / Math.max(1, st.nb); const a = d > 0 && d * st.nb < 1 ? 0 : d, b = S.I[i] >= 1 ? Math.max(a + f, a + one) : a; return [a > .9995 ? 1.1 : a, b > .9995 ? 1.1 : b, r > 0 ? Math.min(1.1, b + r) : b]; };
  async function open(i) {
    if (busy || !list?.[C[i].i] || typeof DecompressionStream === 'undefined') return false; busy = true; const my = ++token; lite = (navigator.deviceMemory || 8) < 6 || low3();
    try { if (!el) start(); stage.classList.add('incity'); pill(i, true); const s = await build(i, my); if (!s) { busy = false; return false; } drop(); st = s; Object.assign(cam, { x: 0, y: 0, d: 2900, want: 850, yaw: .5, p: .75 }); el.classList.add('on'); pill(i); } catch (e) { console.error(e); if (my === token) { busy = false; close(true); say(L ? 'This city did not load' : 'Αυτή η πόλη δεν φόρτωσε', '', 3000, 5); } return false; } busy = false; return true;
  }
  function close(now) { token++; busy = false; stage.classList.remove('incity'); el?.classList.remove('on'); $('#cityP')?.remove(); if (st) { drop(); dirty = true; } if (typeof hud === 'function' && S) hud(); }
  let pt = 0; function pill(i, wait) { let b = $('#cityP'); if (!b) { b = document.createElement('div'); b.id = 'cityP'; $('#game').append(b); b.onclick = e => { if (e.target.closest('button')) { snd('tap'); close(); } }; } const c = list[C[i].i]; b.innerHTML = `<button aria-label="${L ? 'Back to the world map' : 'Πίσω στον χάρτη'}"><svg viewBox="0 0 24 24" width="22" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M15 5l-7 7 7 7"/></svg></button><span><b>${esc(c[L ? 0 : 1])}</b><small></small></span><i>© OpenStreetMap contributors, OpenMapTiles</i>`; b.dataset.i = i; b.classList.toggle('w', !!wait); info(); }
  function info() { const b = $('#cityP'); if (!b || !S) return; const i = +b.dataset.i, pc = v => { const q = 100 * v / C[i].p; return (q > 0 && q < .1 ? (L ? '<0.1' : '<0,1') : q.toLocaleString(loc(), { maximumFractionDigits: q < 10 ? 1 : 0 })) + '%'; }; const h = b.classList.contains('w') ? (L ? 'Loading the streets' : 'Φορτώνουν οι δρόμοι') : `${esc(cn(i))} · ${t('infected')} ${pc(S.I[i])} · ${t('dead')} ${pc(S.D[i])}`; const s = b.querySelector('small'); if (s.textContent !== h) s.innerHTML = h; }
  const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; };
  function draw(now) {
    if (!st || !gl || gl.isContextLost()) return; const W0 = Math.round(W * DPR * (lite ? .75 : 1)), H0 = Math.round(H * DPR * (lite ? .75 : 1)); if (el.width !== W0 || el.height !== H0) { el.width = W0; el.height = H0; P.fb = null; }
    cam.d += (cam.want - cam.d) * .10; cam.p = clamp(1.02 - (1 - clamp((cam.d - 150) / 2300, 0, 1)) * .66, .3, 1.05) + (cam.tilt || 0); const r = Math.hypot(cam.x, cam.y); if (r > 1150) { cam.x *= 1150 / r; cam.y *= 1150 / r; } const gy = st.hg(cam.x, cam.y), cp = Math.cos(cam.p), sp = Math.sin(cam.p), e = [cam.x + Math.sin(cam.yaw) * cp * cam.d, gy + sp * cam.d, cam.y + Math.cos(cam.yaw) * cp * cam.d]; e[1] = Math.max(e[1], st.hg(e[0], e[2]) + 25);
    const f = [cam.x - e[0], gy - e[1], cam.y - e[2]], fl = Math.hypot(...f); f.forEach((v, k) => f[k] = v / fl); const s = [-f[2], 0, f[0]], sl = Math.hypot(...s) || 1; s[0] /= sl; s[2] /= sl; const u = [s[1] * f[2] - s[2] * f[1], s[2] * f[0] - s[0] * f[2], s[0] * f[1] - s[1] * f[0]], dt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], VM = [s[0], u[0], -f[0], 0, s[1], u[1], -f[1], 0, s[2], u[2], -f[2], 0, -dt(s, e), -dt(u, e), dt(f, e), 1], nr = Math.max(4, cam.d * .06), fr = cam.d + 6000, tn = 1 / Math.tan(.36), PM0 = [tn * H0 / W0, 0, 0, 0, 0, tn, 0, 0, 0, 0, (fr + nr) / (nr - fr), -1, 0, 0, 2 * fr * nr / (nr - fr), 0]; const M4 = mul(PM0, VM); st.M = M4; st.e = e;
    const c = list[C[st.i].i], doy = ((S.day % 365) + 365) % 365, lo = (window.__sun ?? 2.2 - now / 1000 / TURN * 6.28318), de = .409 * Math.sin((doy - 80) / 365 * 6.28318), la = c[2] * Math.PI / 180, ha = c[3] * Math.PI / 180 - lo, sel0 = Math.sin(la) * Math.sin(de) + Math.cos(la) * Math.cos(de) * Math.cos(ha), D = ((v) => v * v * (3 - 2 * v))(clamp((sel0 + .09) / .21, 0, 1)), low = Math.max(.28, sel0), sx0 = -Math.sin(ha), nh = Math.hypot(sx0, .45, low * 1.2), sun = [sx0 / nh, low * 1.2 / nh, .45 / nh], mix3 = (a, b, k) => a.map((v, q) => v + (b[q] - v) * k), tw = D * (1 - D) * 4, fog = mix3(mix3([.040, .050, .088], [.60, .70, .82], D), [.52, .30, .22], tw * .45);
    const w = nums(st.i); if (!st.S) st.S = w; else st.S = st.S.map((v, k) => v + (w[k] - v) * .06);
    gl.viewport(0, 0, W0, H0); gl.clearColor(...fog, 1); gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const uni = q => { gl.useProgram(q.p); gl.uniformMatrix4fv(q.u.uM, false, M4); gl.uniform1f(q.u.uT, now / 1000 % 1000); gl.uniform1f(q.u.uD, D); gl.uniform1f(q.u.uCol, S.col?.[st.i] || 0); gl.uniform4f(q.u.uS, ...st.S, 0); gl.uniform3f(q.u.uCam, ...e); gl.uniform3f(q.u.uFog, ...fog); gl.uniform3f(q.u.uSunV, ...sun); };
    for (let k = 0; k < 4; k++) gl.disableVertexAttribArray(k); uni(P.g); st.t.forEach((t0, k) => { gl.activeTexture(gl.TEXTURE0 + k); gl.bindTexture(gl.TEXTURE_2D, t0); }); gl.uniform1i(P.g.u.g1, 0); gl.uniform1i(P.g.u.g2, 1); gl.uniform1i(P.g.u.gk, 2); gl.bindBuffer(gl.ARRAY_BUFFER, st.gb); [[0, 3, 0], [1, 3, 12], [2, 2, 24]].forEach(([k, n, o]) => { gl.enableVertexAttribArray(k); gl.vertexAttribPointer(k, n, gl.FLOAT, false, 32, o); }); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, st.ib); gl.drawElements(gl.TRIANGLES, st.ni, gl.UNSIGNED_SHORT, 0);
    uni(P.b); gl.bindBuffer(gl.ARRAY_BUFFER, st.vb); gl.enableVertexAttribArray(3); gl.vertexAttribPointer(0, 3, gl.SHORT, false, 20, 0); gl.vertexAttribPointer(1, 2, gl.SHORT, false, 20, 6); gl.vertexAttribPointer(2, 3, gl.BYTE, true, 20, 10); gl.vertexAttribPointer(3, 3, gl.UNSIGNED_BYTE, true, 20, 14); gl.drawArrays(gl.TRIANGLES, 0, st.nv);
    if (!lite && D < .97) glow(W0, H0, (1 - D) * .62); if (now - pt > 300) { pt = now; info(); }
  }
  function glow(w, h, k) {
    const a = w >> 2, b = h >> 2; if (!P.fb) { P.src && [P.src, ...(P.tx || [])].forEach(t => gl.deleteTexture(t)); const mk = (x, y) => { const t = gl.createTexture(); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, x, y, 0, gl.RGB, gl.UNSIGNED_BYTE, null); for (const [q, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, q, v); return t; }; P.src = mk(w, h); P.tx = [mk(a, b), mk(a, b)]; P.fb = P.tx.map(t => { const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return f; }); gl.bindFramebuffer(gl.FRAMEBUFFER, null); }
    gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, P.src); gl.copyTexSubImage2D(gl.TEXTURE_2D, 0, 0, 0, 0, 0, w, h); gl.disable(gl.DEPTH_TEST); gl.useProgram(P.q.p); gl.uniform1i(P.q.u.t, 3); gl.bindBuffer(gl.ARRAY_BUFFER, P.quad); for (let q = 1; q < 4; q++) gl.disableVertexAttribArray(q); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const pass = (fb, src, m, x, y, vw, vh) => { gl.bindFramebuffer(gl.FRAMEBUFFER, fb); gl.viewport(0, 0, vw, vh); gl.bindTexture(gl.TEXTURE_2D, src); gl.uniform1f(P.q.u.k, m); gl.uniform2f(P.q.u.s, x, y); gl.drawArrays(gl.TRIANGLES, 0, 3); }; pass(P.fb[0], P.src, 0, 2 / w, 2 / h, a, b); pass(P.fb[1], P.tx[0], 1, 1 / a, 0, a, b); pass(P.fb[0], P.tx[1], 1, 0, 1 / b, a, b); pass(P.fb[1], P.tx[0], 1, 2.2 / a, 0, a, b); pass(P.fb[0], P.tx[1], 1, 0, 2.2 / b, a, b); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); pass(null, P.tx[0], 2, k, 0, w, h); gl.disable(gl.BLEND);
  }
  // fingers: one moves, two zoom and turn
  const pan = (dx, dy) => { const k = cam.d * .72 / H, c = Math.cos(cam.yaw), s = Math.sin(cam.yaw), v = dy / Math.max(.45, Math.sin(cam.p)); cam.x -= (dx * c + v * s) * k; cam.y -= (-dx * s + v * c) * k; }, turn = a => { cam.yaw += a; }, tilt = v => { cam.tilt = clamp((cam.tilt || 0) + v, -.35, .5); };
  const zoom = k => { cam.want = clamp(cam.want / k, 170, 4200); if (cam.want > 3300) close(); };
  return { load, open, close, draw, pan, turn, tilt, zoom, info, has: i => !!list?.[C[i].i] && typeof DecompressionStream !== 'undefined', name: i => list[C[i].i][L ? 0 : 1], at: i => list[C[i].i].slice(4, 6), get on() { return !!st; }, get busy() { return busy; }, get i() { return st?.i ?? -1; }, cam, get houses() { return st?.nb; }, stateOf: () => st?.S };
})();

/* ---------- touch and mouse ---------- */
const pts = new Map(); let moved = 0, pinch = 0, pinA = 0, deep = 1; fx.addEventListener('contextmenu', e => e.preventDefault());
fx.addEventListener('pointerdown', e => { try { fx.setPointerCapture(e.pointerId); } catch {} pts.set(e.pointerId, local(e)); if (pts.size === 1) moved = 0; else { moved = 99; pinch = 0; } });
fx.addEventListener('pointermove', e => { const p = pts.get(e.pointerId); if (!p || !S) return; const q = local(e), dx = q[0] - p[0], dy = q[1] - p[1]; p[0] = q[0]; p[1] = q[1];
  if (CITY.on) { if (pts.size === 1) { moved += Math.abs(dx) + Math.abs(dy); if (moved > 7) { if (e.buttons & 2) { CITY.turn(-dx * .006); CITY.tilt(dy * .004); } else CITY.pan(dx, dy); } } else { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), n = Math.atan2(b[1] - a[1], b[0] - a[0]); if (pinch) { CITY.zoom(d / pinch); let v = n - pinA; v = Math.atan2(Math.sin(v), Math.cos(v)); CITY.turn(v); } pinch = d; pinA = n; } return; }
  if (pts.size === 1) { moved += Math.abs(dx) + Math.abs(dy); if (moved > 7) { V.x -= dx / V.z; V.y -= dy / V.z; } } else { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) zoomAt((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, d / pinch); pinch = d; } clampV(); dirty = true; });
const up = e => { if (!pts.has(e.pointerId)) return; pts.delete(e.pointerId); pinch = 0; if (e.type === 'pointerup' && moved < 8 && S) tap(...local(e)); }; fx.addEventListener('pointerup', up); fx.addEventListener('pointercancel', up);
fx.addEventListener('wheel', e => { e.preventDefault(); if (CITY.on) { CITY.zoom(Math.exp(-e.deltaY * .0014)); return; } if (CITY.busy) return; zoomAt(...local(e), Math.exp(-e.deltaY * .0014)); clampV(); dirty = true; }, { passive: false });
function zoomAt(x, y, k) { if (k > 1 && V.z >= ZMAX * .995) { deep *= k; if (deep > 1.35) { deep = 1; const i = nearCity(x, y, Math.min(W, H) * .45); if (i >= 0) return enterCity(i); } } else deep = 1; const ax = wx(x), ay = wy(y); V.z = clamp(V.z * k, minZ, ZMAX); V.x = ax - (x - W / 2) / V.z; V.y = ay - (y - H / 2) / V.z; }
function countryAt(x, y) {
  const X = wx(x), Y = wy(y), u = Math.floor((X + M) / TW * IW), v = Math.floor((Y + M) / TH * IH); if (u >= 0 && v >= 0 && u < IW && v < IH && ID[v * IW + u]) return ID[v * IW + u] - 1;
  let hit = -1, m = 22 / V.z; for (let i = 0; i < NC; i++) { const d = Math.hypot(C[i].x - X, C[i].y - Y); if (d < m) { m = d; hit = i; } } return hit;
}
// a bubble bursts, by a finger or by itself (the chemotaxis perk)
function burst(b, auto) { const p = orbPos(b), o = pop(S, b.id); if (!o) return; snd(o.k === 'dna' ? 'pop' : 'cure'); if (!auto) navigator.vibrate?.(8); floats.push({ x: p[0], y: p[1], t: 0, s: o.k === 'dna' ? '+' + o.got : '−1%', c: o.k === 'dna' ? '#ff9a90' : '#5af0cc' }); hud(); }
function tap(x, y) {
  if (tip) endTip();
  if (aim) { const i = countryAt(x, y); if (i >= 0) { aim = false; fire(i); } return; }
  let best = null, bd = 30; for (const o of S.orbs) { const [u, v] = orbPos(o), d = Math.hypot(u - x, v - 14 - y); if (d < bd) { bd = d; best = o; } }
  if (best) { burst(best); return; }
  if (!CITY.on) for (const i of S.labs) if (Math.hypot(sx(C[i].x) - x, sy(C[i].y) - y) < 24) { sel = i; snd('flask'); card(); dirty = true; return; }
  if (CITY.on) return; if (V.z > 3.4) { const i = nearCity(x, y, 26); if (i >= 0) return enterCity(i); }
  sel = countryAt(x, y); if (sel >= 0) snd('tap'); card(); dirty = true;
}
function fire(i) { if (!power(S, i)) return; snd('pow'); navigator.vibrate?.([20, 40, 40]); newsT = 0; events(); dirty = true; hud(); setSpeed(held); save(); }
$('#pwB').onclick = () => { if (!S || S.start < 0 || S.over) return; const P = STRAINS[S.type].pw; if (aim) { aim = false; newsT = 0; $('#news span').style.opacity = 0; setSpeed(held); return; } if (!powerReady(S)) { say(`${tx(P.n)}: ${P.once && S.awake ? t('used') : Math.floor(S.pw * 100) + '%'}. ${tx(P.d)}`, '', 4000, 4); return; } if (P.aim) { CITY.close(); setSpeed(0); aim = true; newsT = 0; say(`${tx(P.n)}: ${t('aim')}`, 'good', 1e9, 9); hud(); } else open('power'); };
addEventListener('keydown', e => { if (!S || e.target.tagName === 'INPUT') return; if (sheet) return; if (e.key === ' ') { e.preventDefault(); setSpeed(speed ? 0 : held); } if ('123'.includes(e.key)) setSpeed([1, 2, 4][e.key - 1]); if (e.key === 'e') open('evo'); });

/* ---------- panels ---------- */
// the season of a country and what it does to this strain
const season = i => { const k = C[i].tilt; if (!k || S.start < 0) return ''; const a = (S.day - 14) / 365 * 2 * Math.PI, u = Math.cos(a) * Math.sign(k), v = Math.sin(a) * Math.sign(k), n = Math.abs(u) > .7071 ? (u > 0 ? 'winter' : 'summer') : v > 0 ? 'spring' : 'autumn', e = SEASON[S.type] * cold(S, i); return `<br>${t(n)}${Math.abs(e) > .035 ? `: <b style="color:var(--ink)">${t(e > 0 ? 'easier' : 'harder')}</b>` : ''}`; };
/* ---------- the guide of the first game ---------- */
let tip = null;
function guide() {
  if (!S || S.over || sheet && sheet !== 'evo' || tip || CITY.on || CITY.busy) return; const g = store.get('guide') || {}; if (g.off) return;
  const lab = S.labs.find(i => S.I[i] > 1), when = { det: !S.seen && S.det > .12, pick: S.start < 0, orb: S.orbs.some(o => o.k === 'dna' && o.t < 8), evo: S.start >= 0 && !sheet && S.bought === 0 && Object.values(STRAINS[S.type].nodes).some(n => n.inf && canBuy(S, n)), tree: sheet === 'evo', power: !sheet && powerReady(S), seen: !!S.seen && !sheet, lab: lab >= 0 && !sheet, kill: !sheet && S.nCountries > NC * .85 && (S.tI + S.tD) > WORLD * .5 };
  const n = GUIDE.find(n => !g[n.id] && when[n.id] && (n.id === 'tree') === (sheet === 'evo')); if (!n) return;
  tip = n; g[n.id] = 1; store.set('guide', g); if (speed) held = speed; const was = speed; speed = 0; hud();
  const el = $('#tip'), at = { orb: () => { const o = S.orbs.find(o => o.k === 'dna'), p = orbPos(o); o.t = 0; return [p[0], p[1] - 14, 34]; }, lab: () => [sx(C[lab].x), sy(C[lab].y), 32] }[n.id], hl = { evo: '#evoB', power: '#pwB', seen: '#worldB .rows', det: '#worldB .rows' }[n.id];
  el.innerHTML = `<p>${tx(n.s)}</p><div><button class="soft" id="tipOff">${t('skipall')}</button><button class="red" id="tipOk">${t('gotit')}</button></div>`; el.hidden = false; el.dataset.go = was;
  const r = $('#ring'); r.hidden = !at && !hl; if (at) { const [x, y, q] = at(); r.style.cssText = `left:${x - q}px;top:${y - q}px;width:${q * 2}px;height:${q * 2}px`; } if (hl) { const b = $(hl), q = b.getBoundingClientRect(), a = $('#app').getBoundingClientRect(), z = 7; let x = q.left - a.left, y = q.top - a.top, w = q.width, h = q.height; if (rot) { [x, y, w, h] = [q.top - a.top, a.right - q.right, q.height, q.width]; } r.style.cssText = `left:${x - z}px;top:${y - z}px;width:${w + 2 * z}px;height:${h + 2 * z}px;border-radius:${Math.min(40, h)}px`; }
  const ty = at ? at()[1] : -1; el.classList.toggle('low', n.id === 'tree' || ty >= 0 && ty < H * .5); el.classList.toggle('high', ty >= H * .5);
}
function endTip(off) { const el = $('#tip'); if (!tip) return; tip = null; el.hidden = true; $('#ring').hidden = true; if (off) store.set('guide', { off: 1 }); if (+el.dataset.go && !sheet && S && !S.over) setSpeed(+el.dataset.go); }
$('#tip').onclick = e => { if (e.target.closest('#tipOk')) endTip(); else if (e.target.closest('#tipOff')) endTip(true); };
function card() {
  const el = $('#card'), on = sel >= 0 && S; stage.classList.toggle('withcard', !!on); el.hidden = !on; if (!on) return; const c = C[sel], i = sel, w = v => (100 * v / c.p).toFixed(1) + '%', cl = climate(S, i);
  const g = k => { const v = S[k][i]; return `<span class="${v < 0 ? 'na' : v ? '' : 'no'}">${t(k)}<br>${t(v < 0 ? 'none' : v ? 'open' : 'shut').replace('δεν υπάρχουν', '–').replace('none', '–')}</span>`; };
  el.innerHTML = `<button class="x" aria-label="${t('close')}">${X}</button><h2>${esc(cn(i))}</h2><p>${num(c.p)} ${t('people')}<br>${t(cl)}, ${t(dryOf(S, i) ? 'dry' : 'wet')}. ${t(['poor', 'mid', 'rich'][wealth(S, i)])}.${season(i)}${S.react[i] && !(S.col?.[i] > 1) ? `<br>${t('react')}: <b style="color:var(--ink)">${t('r' + S.react[i])}</b>` : ''}</p>${S.col?.[i] ? `<div class="soc s${S.col[i]}"><b>${t('c' + S.col[i])}</b><span>${t('d' + S.col[i])}</span><i></i><i></i><i></i><i></i></div>` : ''}` + (S.start < 0 ? `<button class="red" id="hereB">${t('here')}</button>` :
    `<div class="bar" style="margin-top:6px"><i style="width:${w(S.D[i])};background:var(--dead)"></i><i style="width:${w(S.I[i])};background:var(--red)"></i><i style="width:${w(S.R[i])};background:var(--teal)"></i></div><div class="nums"><span>${t('infected')}<b>${num(S.I[i])}</b></span><span>${t('dead')}<b>${num(S.D[i])}</b></span><span>${t(S.R[i] > 1 ? 'cured' : 'healthy')}<b>${num(Math.max(0, c.p - S.I[i] - S.D[i]))}</b></span></div>` + (S.labs.includes(i) ? `<button class="lab" id="labB" ${S.dna < labCost(S) || S.I[i] < 1 ? 'disabled' : ''}>${t('breaklab')}: ${labCost(S)} DNA</button>${S.I[i] < 1 ? `<p>${t('labneed')}</p>` : ''}` : `<div class="gates">${g('air')}${g('sea')}${g('land')}</div>`) + (CITY.has(i) && modern() ? `<button class="soft" id="cityB">${CITY.name(i)} ${t('in3d')}</button>` : ''));
}
$('#card').onclick = e => {
  if (e.target.closest('.x')) { sel = -1; card(); dirty = true; }
  else if (e.target.closest('#hereB')) { S.start = sel; infect(S, sel, 1); S.tI = 1; pulses.push({ x: C[sel].x, y: C[sel].y, t: 0, c: '#ff5a4e', r: 60 }); newsT = 0; say(`${t('day')} 1: ${S.name}, ${cn(sel)}`, 'good'); sel = -1; card(); snd('pow'); dirty = true; setSpeed(1); }
  else if (e.target.closest('#cityB')) enterCity(sel);
  else if (e.target.closest('#labB')) { const i = sel; if (breakLab(S, i)) { snd('lab'); pulses.push({ x: C[i].x, y: C[i].y, t: 0, c: '#2fd0ac' }); newsT = 0; say(L ? `AEGIS lab in ${cn(i)} is contaminated. Cure −3%` : `Μολύνθηκε το εργαστήριο της AEGIS: ${cn(i)}. Θεραπεία −3%`, 'good'); card(); hud(); } }
};
function hud() { if (S && S.tD / WORLD >= .7 && !bus.sing && bus.a) mood();
  if (!S) return; const f = formOf(S), wi = $('#who img'), P = STRAINS[S.type].pw; if (wi.dataset.f !== S.type + f) { wi.dataset.f = S.type + f; wi.src = form(S.type, f); } if (f > shown) { shown = f; say(`${S.name}: ${L ? 'it has taken a new form' : 'πήρε νέα μορφή'}`, 'good', 4000, 5); } else shown = f;
  $('#who b').textContent = S.name; const d = new Date(HIST[S.scen]?.year || 2027, 0, 1 + S.day); $('#who span').textContent = `${t('day')} ${S.day}, ${d.toLocaleDateString(L ? 'en-GB' : 'el-GR', { month: 'short', year: 'numeric' })}`;
  document.querySelectorAll('#speed [data-s]').forEach(b => b.setAttribute('aria-pressed', b.dataset.s == speed));
  const ev = $('#evoB'); ev.classList.toggle('can', Object.values(STRAINS[S.type].nodes).some(n => canBuy(S, n))); const h = `${img('dna')}<span><b>${S.dna}</b>${t('evolve')}</span>`; if (ev.dataset.h !== h) { ev.dataset.h = h; ev.innerHTML = h; }
  const pb = $('#pwB'); pb.style.setProperty('--k', (P.once && S.awake ? 0 : S.pw * 100) + '%'); pb.classList.toggle('on', powerReady(S)); pb.setAttribute('aria-label', `${t('power')}: ${tx(P.n)}`);
  const w = v => (v / WORLD * 100) + '%'; $('#worldB').innerHTML = `<span><span class="l"><span>${t('infected')} <b>${num(S.tI)}</b></span><span>${t('dead')} <b>${num(S.tD)}</b></span></span><span class="bar"><i style="width:${w(S.tD)};background:var(--dead)"></i><i style="width:${w(S.tI)};background:var(--red)"></i><i style="width:${w(S.tR)};background:var(--teal)"></i></span></span><span class="rows"><span><span class="l"><span id="detL">${t(S.seen ? 'alert' : 'det')} <b>${detNow()}%</b></span></span><span class="bar"><i style="width:${(S.seen ? S.alert : S.det) * 100}%;background:#ffc14d"></i></span></span><span><span class="l"><span>${t('cure')} <b>${Math.floor(S.cure)}%</b></span><span>${S.nCountries}/${NC}</span></span><span class="bar"><i style="width:${S.cure}%;background:${S.hold > S.day ? '#8fb8ff' : 'var(--teal)'}"></i></span></span></span>`;
}
// 100% is written only when they have really found it
const detNow = () => Math.floor((S.seen ? S.alert : S.det) * 100);
function open(k) { if (k === 'end' && S?.gift) k = 'gift'; if (!sheet && speed) held = speed; sheet = k; speed = 0; const evo = k === 'evo'; mood(); $('#evo').hidden = !evo; $('#sheet').hidden = evo; render(); if (S) hud(); }
function closeSheet() { const was = sheet; sheet = null; $('#sheet').hidden = $('#evo').hidden = true; if (S?.offer) return open('draft'); if (S?.over) return was === 'end' ? null : open('end'); if (S && S.start >= 0 && was) setSpeed(held || 1); }
function setSpeed(s) { if (tip && s) return endTip(); mood(); if (S && S.start < 0) s = 0; if (s && aim) { aim = false; newsT = 0; } speed = s; if (s) held = s; hud(); }
$('#speed').onclick = e => { const b = e.target.closest('[data-s]'); if (b && S && S.start >= 0) setSpeed(+b.dataset.s); };
$('#menuB').onclick = () => open('menu'); $('#evoB').onclick = () => { if (tip) { $('#tip').dataset.go = 0; endTip(); } open('evo'); }; $('#worldB').onclick = () => open('world');
const effects = n => { const o = []; for (const [k, v] of [['inf', n.inf], ['sev', n.sev], ['let', n.let]]) if (v) o.push(`${t(k)} +${v}`); for (const f in n.fx) { const v = Math.round(n.fx[f] * 100); if (FX[f]) o.push(`${tr(FX[f])[L]} +${v}%`); else if (FXS[f]) o.push(tr(FXS[f](v))[L]); else if (f === 'back') o.push(`${t('cure')} −${n.fx.back}%`); } return o; };
const add = c => [c.inf && `${t('inf')} +${c.inf}`, c.let && `${t('let')} +${c.let}`].filter(Boolean).join(', ');
// the three tabs: which rows of each strain are transmission and which are abilities. Rows 4 and 5 are always symptoms, the only traits that raise detection
const SPREAD = { virus: [1, 3], bact: [0, 1], fung: [0, 1], para: [0, 3], prion: [1, 2], ice: [0, 2] }, TABC = ['#ffc14d', '#ff6a5e', '#7ab8ff']; let tab = 0;
const tabRows = i => i === 1 ? [4, 5] : i ? [0, 1, 2, 3].filter(r => !SPREAD[S.type].includes(r)) : SPREAD[S.type], tabOf = n => [0, 1, 2].find(i => tabRows(i).includes(n.b));
function evo() {
  const el = $('#evo'), s = stats(S), G = STRAINS[S.type], N = G.nodes, old = $('#tree'), pos = old ? [old.scrollLeft, old.scrollTop] : [0, 0], f = formOf(S), big = !rot && W >= 1200 && H >= 620;
  if (!node || !N[node]) { const l = tabRows(0).flatMap(r => G.b[r].t); node = (l.find(n => canBuy(S, n)) || l[0]).id; } tab = tabOf(N[node]); const rows = tabRows(tab);
  const lab = big ? 106 : 80, cw = Math.max(big ? 100 : 87, (W * (big ? .94 : 1) - (big ? 290 : W < 800 ? 196 : 216) - lab) / 7), rh = Math.max(110, big ? (H - 190) / 2.3 : (H - 116) / 2.15), X0 = c => lab + (c + .5) * cw, Y0 = r => 58 + rows.indexOf(r) * rh, R = 24, wi = lab + 7 * cw, hi = 58 + rh + 62, cur = N[node], mates = new Map(cur.combos.map(c => [c.need.find(k => k !== node), c]));
  let g = '', chips = ''; const used = [], at = (x, y, dy) => { while (used.some(u => Math.abs(u[0] - x) < 32 && Math.abs(u[1] - y) < 19)) y += dy; used.push([x, y]); return y; };
  for (const b of rows.map(i => G.b[i])) for (const n of b.t) if (n.prev) { const p = N[n.prev]; g += `<path d="M${X0(p.c) + R} ${Y0(p.b)}H${X0(n.c) - R}" stroke="${S.has[n.id] ? '#e2323a' : '#ffffff38'}" stroke-width="3"/>`; }
  const list = G.c.map(c => ({ c, foc: c.need.includes(node), on: c.need.every(k => S.has[k]), k: !c.inf || c.let > c.inf })).sort((a, b) => a.foc - b.foc);
  for (const { c, foc, on, k } of list) {
    let [a, b] = c.need.map(k => N[k]); if (a.b > b.b || (a.b === b.b && a.c > b.c)) [a, b] = [b, a]; if (!rows.includes(a.b) && !rows.includes(b.b)) continue;
    if (rows.includes(a.b) !== rows.includes(b.b)) { const q = rows.includes(a.b) ? a : b, o = q === a ? b : a, col = TABC[tabOf(o)], y = at(X0(q.c) + 20, Y0(q.b) - 34, -19); chips += `<i class="chip xt ${on ? 'on' : foc ? '' : 'dimd'}" style="left:${X0(q.c) + 20}px;top:${y}px;font-style:normal;border-color:${col}"><u style="background:${col}"></u>+${c.inf + c.let}</i>`; continue; } // the other half is in another tab: a dot in its colour
    const x1 = X0(a.c), y1 = Y0(a.b), x2 = X0(b.c), y2 = Y0(b.b); let d, mx, my;
    if (a.b === b.b) { const far = b.c - a.c, h = 24 + Math.min(10, far * 5); d = `M${x1 + 6} ${y1 - R}C${x1 + 14} ${y1 - R - h * .75} ${x2 - 14} ${y1 - R - h * .75} ${x2 - 6} ${y1 - R}`; mx = (x1 + x2) / 2; my = y1 - R - h * .55; for (const o of [0, 33, -33, 66, -66]) if (!used.some(u => Math.abs(u[0] - mx - o) < 32 && Math.abs(u[1] - my) < 19)) { mx += o; break; } used.push([mx, my]); }
    else { const k = x2 >= x1 ? 1 : -1, gx = clamp(x1 + k * cw / 2, lab + 4, wi - 6), ty = y2 - 36, e = x2 - (x2 >= gx ? 11 : -11), s1 = Math.sign(e - gx) || 1; d = `M${x1 + 22 * k} ${y1 + 9}Q${gx} ${y1 + 11} ${gx} ${y1 + 32}V${ty - 7}Q${gx} ${ty} ${gx + 7 * s1} ${ty}H${e - 5 * s1}Q${e} ${ty} ${e} ${y2 - R + 1}`; mx = gx; my = at(gx, y1 + rh - 40, rh); }
    const col = k ? '#ff6a5e' : '#ffc14d'; g += `<path d="${d}" fill="none" stroke="${col}" stroke-width="${foc ? 3 : 2}" stroke-linecap="round" opacity="${foc || on ? 1 : .32}" ${on ? '' : 'stroke-dasharray="2 6"'}/>`; chips += `<i class="chip ${k ? 'k' : ''} ${on ? 'on' : foc ? '' : 'dimd'}" style="left:${mx}px;top:${my}px;font-style:normal">+${c.inf + c.let}</i>`;
  }
  const nd = n => { const own = S.has[n.id], lock = n.prev && !S.has[n.prev], mt = mates.get(n.id); return `<button class="nd ${own ? 'own' : lock ? 'lock' : canBuy(S, n) ? 'can' : ''} ${node === n.id ? 'sel' : ''} ${mt ? 'mate' + (mt.let > mt.inf ? ' k' : '') : ''}" data-n="${n.id}" style="left:${X0(n.c) - cw / 2}px;top:${Y0(n.b) - 26}px;width:${cw}px"><s>${img(n.ic)}${own || lock ? '' : `<em>${costOf(S, n)}</em>`}</s>${tx(n.n)}${n.sev ? `<small class="eye">${t('det')} ${'▲'.repeat(n.sev < 4 ? 1 : n.sev < 9 ? 2 : 3)}</small>` : ''}</button>`; };
  const own = S.has[cur.id], lock = cur.prev && !S.has[cur.prev], cb = cur.combos.map(c => { const o = N[c.need.find(k => k !== node)], on = c.need.every(k => S.has[k]); return `<button class="cb ${c.let > c.inf ? 'k' : ''}" data-n="${o.id}">${img(o.ic)}<span><b>${tx(c.n)}</b><br>${tx(o.n)}${on ? ', ' + t('active') : ''}<br>${add(c)}</span></button>`; }).join('');
  const act = own ? (cur.sym ? `<button class="soft" id="dropB" ${canDrop(S, cur) ? '' : 'disabled'}>${t('undo')} (2)</button>` : `<button class="soft" disabled>${t('owned')}</button>`) : `<button class="red" id="buyB" ${canBuy(S, cur) ? '' : 'disabled'}>${t('buy')}: ${costOf(S, cur)}</button>`;
  el.innerHTML = `<header><h2>${esc(S.name)}</h2><div class="m"><span>${t('inf')} <b>${Math.round(s.inf * s.mul)}</b></span><span>${t('sev')} <b>${Math.round(s.rawSev)}</b></span><span>${t('let')} <b>${Math.round(s.rawLet)}</b></span><span style="color:#ffc14d">${t('combos')} <b style="color:inherit">${G.c.filter(c => c.need.every(k => S.has[k])).length}/${G.c.length}</b></span></div><span class="red dna">${img('dna')}${S.dna} DNA</span><button class="xb" data-x aria-label="${t('close')}">${X}</button></header><div class="tabs">${[0, 1, 2].map(i => { const l = tabRows(i).flatMap(r => G.b[r].t); return `<button data-tab="${i}" aria-pressed="${i === tab}" style="--c:${TABC[i]}">${t('tab' + i)}<small>${l.filter(n => S.has[n.id]).length}/${l.length}</small></button>`; }).join('')}<span style="color:${TABC[tab]}">${t(tab === 1 ? 'tabsee' : 'tabhid')}</span></div><div id="tree"><div class="ghost"><img src="${form(S.type, f)}" alt=""></div><div class="in" style="width:${wi}px;height:${hi}px"><svg width="${wi}" height="${hi}">${g}</svg>${rows.map(i => [G.b[i], i]).map(([b, i]) => `<div class="rn" style="top:${Y0(i) - 16}px">${tx(b.n)}</div>${b.t.map(nd).join('')}`).join('')}${chips}</div></div><div id="info" class="pane"><div class="s"><div class="top">${img(cur.ic)}<h3>${tx(cur.n)}</h3></div><p>${tx(cur.d)}</p><ul>${effects(cur).map(e => `<li>${e}</li>`).join('')}</ul>${lock && !own ? `<p>${t('locked')}</p>` : ''}${cb ? `<h4>${t('with')}</h4>${cb}` : ''}</div><div class="go">${act}</div></div>`;
  const tr2 = $('#tree'); [tr2.scrollLeft, tr2.scrollTop] = pos;
}
let bookT = 'virus';
const head = h => `<div class="hd"><h2>${h}</h2><button class="xb" data-x aria-label="${t('close')}">${X}</button></div>`, key = () => `<div class="key"><span style="color:#ff7a72">${t('infected')} ${num(S.tI)}</span><span style="color:#cfc3bb">${t('dead')} ${num(S.tD)}</span><span style="color:var(--teal)">${t('cure')} ${Math.floor(S.cure)}%</span></div><canvas id="chart"></canvas>`;
function render() {
  if (sheet === 'evo') return evo(); const el = $('#sheet>div'), k = sheet;
  if (k === 'world') { const list = C.map((c, i) => i).sort((a, b) => (S.D[b] + S.I[b]) / C[b].p - (S.D[a] + S.I[a]) / C[a].p || C[b].p - C[a].p); el.innerHTML = head(t('world')) + `<div class="bd">${why()}${key()}${S.perks?.length ? `<h3>${t('leg')}</h3><div class="tags">${S.perks.map(id => `<span>${tx(PERK[id].n)}</span>`).join('')}</div>` : ''}${S.cards.length ? `<h3>${t('muts')}</h3><div class="tags">${S.cards.map(id => `<span>${tx(CARDS.find(c => c.id === id).n)}</span>`).join('')}</div>` : ''}<h3>${t('countries')}</h3><div class="two">${list.map(i => { const p = C[i].p, v = (S.D[i] + S.I[i]) / p; return `<button class="cl" data-c="${i}"><span>${esc(cn(i))}</span><span class="bar"><i style="width:${S.D[i] / p * 100}%;background:var(--dead)"></i><i style="width:${S.I[i] / p * 100}%;background:var(--red)"></i></span><span>${S.hit[i] ? (v > 0 && v < .01 ? '<1%' : Math.floor(v * 100) + '%') : t('clean')}</span></button>`; }).join('')}</div></div>`; chart(); }
  if (k === 'zero') el.innerHTML = head(t('zero')) + `<div class="bd"><p>${t('zerosub')}</p><div class="cards zero">${ZERO.map(z => `<button data-zero="${z.id}" class="${z.id === set.zero ? 'last' : ''}">${img(z.ic)}<b>${tx(z.n)}</b><span>${tx(z.d)}</span><i>${tx(z.b)}</i></button>`).join('')}</div></div>`;
  if (k === 'draft') el.innerHTML = `<div class="hd"><h2>${t('draft')}</h2></div><div class="bd"><p>${t('draftsub')}</p><div class="cards">${S.offer.map(id => { const c = CARDS.find(q => q.id === id); return `<button class="${c.r ? 'rare' : ''}" data-card="${id}">${img(c.ic)}<b>${tx(c.n)}</b>${tx(c.d)}</button>`; }).join('')}</div>${S.swap ? `<button class="soft" id="swapB" style="width:100%;margin-top:8px">${t('reroll')}</button>` : ''}</div>`;
  if (k === 'power') { const P = STRAINS[S.type].pw; el.innerHTML = head(tx(P.n)) + `<div class="bd"><div style="display:flex;gap:14px;align-items:center;margin-bottom:12px"><img src="a/i_${P.ic}.webp" width="110" alt=""><p style="font-size:17px">${tx(P.d)}</p></div><div class="g2"><button class="soft" data-x>${t('cancel')}</button><button class="red" id="fireB">${tx(P.n)}</button></div></div>`; }
  $('#sheet').classList.toggle('wide', ['book', 'ach', 'scen', 'zero'].includes(k));
  if (k === 'scen') { const b = ([id, c]) => `<button data-sc="${id}" aria-pressed="${id === set.scen}">${img(c.ic)}<span><b>${tx(c.n)}</b>${tx(c.d)}${c.x > 1 ? ` ${t('score')} ×${c.x.toLocaleString(loc())}` : ''}</span></button>`, all = Object.entries(SCENS); el.innerHTML = head(t('scen')) + `<div class="bd"><h3>${t('hist')}</h3><div class="sc">${all.filter(([, c]) => c.year).map(b).join('')}</div><h3>${t('rules')}</h3><div class="sc">${all.filter(([, c]) => !c.year).map(b).join('')}</div></div>`; }
  if (k === 'book') { const G = STRAINS[bookT]; el.innerHTML = head(t('book')) + `<div class="bd"><div class="tabs">${Object.entries(STRAINS).map(([id, s]) => `<button data-bk="${id}" aria-pressed="${id === bookT}"><img src="${form(id, 1)}" alt="">${tx(s.n).replace(/ .*/, '')}</button>`).join('')}</div><h3 style="font-size:20px;margin-top:4px">${tx(G.org)}</h3><p>${tx(G.note || T.bookhint)}</p>${Object.values(HIST).filter(h => h.type === bookT).map(h => `<div class="ent">${img(h.ic)}<span><b>${tx(h.n)}</b><span>${tx(h.d)}</span></span></div>`).join('')}${G.b.map(b => `<h3>${tx(b.n)}</h3><div class="two">${b.t.map(n => `<div class="ent">${img(n.ic)}<span><b>${tx(n.n)}</b><span>${tx(n.d)}</span></span></div>`).join('')}</div>`).join('')}<h3>${t('sources')}</h3><div class="src">${G.sources.map(([n, u]) => `<a href="${u}" target="_blank" rel="noopener">${esc(n)}</a>`).join('')}</div></div>`; }
  if (k === 'ach') { const got = store.get('ach') || {}; el.innerHTML = head(`${t('ach')} ${Object.keys(got).length}/${ACH.length}`) + `<div class="bd"><div class="sc">${ACH.map(a => `<div class="ac ${got[a.id] ? 'got' : ''}">${img(a.ic)}<span><b>${tx(a.n)}</b>${tx(a.d)}</span></div>`).join('')}</div></div>`; }
  $('#sheet').classList.toggle('full', k === 'leg');
  if (k === 'leg') {
    const P = legacy(), on = worn(P), cur = PERK[leg] && P.perks.includes(leg) ? PERK[leg] : null, xs = W < 700 ? 450 : 528, at = [19.5, 40.6, 61.4, 82.5].map(v => `calc(50% + ${Math.round((v - 50) / 100 * xs)}px)`), old = el.querySelector('.gr')?.scrollTop || 0;
    const open_ = PERKS.filter(p => P.perks.includes(p.id));
    el.innerHTML = head(`${t('leg')} ${open_.length}/${PERKS.length}`) + `<div class="bd leg"><div class="dn"><img src="a/dna4.webp" alt="">${P.eq.map((id, i) => { const p = PERK[id]; return p ? `<button class="sk r${p.r}" style="left:${at[i]}" data-leg="${id}" aria-label="${tx(p.n)}">${img(p.ic)}</button><span class="lb" style="left:${at[i]}">${tx(p.n)}</span>` : `<span class="sk em" style="left:${at[i]}">+</span>`; }).join('')}</div><div class="rw"><div class="gr">${open_.map(p => `<button class="pk r${p.r} ${on.includes(p.id) ? 'on' : ''}" data-leg="${p.id}" aria-pressed="${p === cur}" aria-label="${tx(p.n)}">${img(p.ic)}</button>`).join('')}${`<span class="pk lk">${img('lock')}</span>`.repeat(PERKS.length - open_.length)}</div><div class="dt">${cur ? `<div class="s"><div class="t">${img(cur.ic)}<h3>${tx(cur.n)}<small style="color:${['', 'var(--dim)', '#7ab8ff', '#ffc14d'][cur.r]}">${t('rar' + cur.r)}</small></h3></div><p class="eff">${tx(cur.e)}</p><p>${tx(cur.d)}</p><a href="${cur.src}" target="_blank" rel="noopener">${t('src')}: ${esc(new URL(cur.src).hostname.replace('www.', ''))}</a></div><button class="${on.includes(cur.id) ? 'soft' : 'red'}" id="wearB" ${!on.includes(cur.id) && on.length > 3 ? 'disabled' : ''}>${t(on.includes(cur.id) ? 'takeoff' : on.length > 3 ? 'legfull' : 'puton')}</button>` : `<div class="s"><p>${t('legsub')}</p><p style="margin-top:8px">${t(open_.length ? 'legtap' : 'legnone')}</p></div>`}</div></div></div>`;
    el.querySelector('.gr').scrollTop = old; return;
  }
  if (k === 'gift') { const p = PERK[S.gift], full = worn(legacy()).length > 3; el.innerHTML = `<div class="bd rev"><small>${t('newleg')}</small><div class="big r${p.r}">${img(p.ic)}</div><h2>${tx(p.n)}</h2><p class="eff">${tx(p.e)}</p><p>${tx(p.d)}</p><div class="g2" style="margin-top:10px"><button class="soft" id="giftNo">${t('later')}</button><button class="red" id="giftYes">${t(full ? 'change' : 'puton')}</button></div></div>`; }
  if (k === 'beta') el.innerHTML = head(t('betaT')) + `<div class="bd beta">${wiped ? `<p class="w">${t('betaW')}</p>` : ''}<p>${t('beta1')}</p><p><b>${t('beta2')}</b> ${t('beta3')}</p><p>${t('beta4')}</p><button class="red" data-x>${t('betaOk')}</button></div>`;
  if (k === 'menu') el.innerHTML = head(t('menu')) + `<div class="bd"><div class="g2"><button class="red" data-x>${t('resume')}</button><button class="soft" id="musB">${t('music')}: ${t(muteM ? 'off' : 'on')}</button><button class="soft" id="sndB">${t('fxs')}: ${t(mute ? 'off' : 'on')}</button><button class="soft" id="gfxB">${t('gfx')}: ${t(low3() ? 'gfxl' : 'gfxh')}</button><button class="soft" id="bookB2">${t('book')}</button><button class="soft" id="achB2">${t('ach')}</button><button class="soft" id="langB">${L ? 'Ελληνικά' : 'English'}</button>${INAPP ? '' : `<button class="soft" id="fullB">${t('full')}</button>`}<button class="soft" id="howB2">${t('how')}</button><button class="soft" id="quitB">${t('quit')}</button></div><p style="text-align:center">Lights Out: Patient Zero ${VERSION}${BETA ? ' beta' : ''}</p></div>`;
  if (k === 'how') el.innerHTML = head(t('how')) + `<div class="bd" style="display:grid;gap:9px;font-size:16px">${t('howtext').split('. ').map(s => `<p>${s.replace(/\.$/, '')}.</p>`).join('')}<button class="soft" id="guideB">${t('guide')}</button><p style="font-size:13px">${t('credits')}<br>${VERSION}</p></div>`;
  if (k === 'end') { const win = S.over === 'win'; el.innerHTML = `<div class="hd"><h2>${t(win ? 'win' : 'lose')}</h2></div><div class="bd"><p>${t(win ? 'winsub' : S.over === 'cure' ? 'losecure' : 'loseburn')}</p><div class="g2" style="align-items:center;margin:8px 0"><div><div class="huge">${S.score.toLocaleString(loc())}</div>${S.rec ? `<b>${t('best')}!</b>` : ''}</div><p>${esc(S.name)}, ${tx(SCENS[S.scen].n)}<br>${S.day} ${t('days')}, ${S.nCountries}/${NC}</p></div>${S.opened ? `<div class="ent opn"><img src="${form(S.opened, 1)}" alt=""><span><b>${t('opened')}: ${tx(STRAINS[S.opened].n)}</b><span>${tx(STRAINS[S.opened].d)}</span></span></div>` : ''}${key()}<button class="red" id="againB" style="width:100%;margin-top:10px">${t('again')}</button></div>`; chart(); }
  const b = el.querySelector('.bd'); if (b) b.scrollTop = 0;
}
function why() {
  const raw = S.why.map(v => v * 100), whole = raw.map(Math.floor); // whole numbers that add up to the figure on the left
  for (let left = detNow() - whole.reduce((a, b) => a + b, 0); !S.seen && left > 0; left--) { const k = raw.map((v, i) => v - whole[i]).reduce((m, v, i, a) => v > a[m] ? i : m, 0); whole[k]++; }
  const pc = i => raw[i] > 0 && whole[i] < 1 ? '<1%' : whole[i] + '%', col = ['#ffc14d', '#ff7a72', '#cfc3bb'];
  if (S.seen) return `<div class="why"><div><b>${t('alert')}</b><div class="huge">${detNow()}%</div></div><div><span class="bar"><i style="width:${S.alert * 100}%;background:#ffc14d"></i></span><p>${t('alertd').replace('{d}', S.seen)}</p></div></div>`;
  return `<div class="why"><div><b>${t('det')}</b><div class="huge">${detNow()}%</div></div><div><span class="bar">${S.why.map((v, i) => `<i style="width:${v * 100}%;background:${col[i]}"></i>`).join('')}</span><div class="k">${S.why.map((v, i) => `<span style="color:${col[i]}">${t('why' + i)} ${pc(i)}</span>`).join('')}${S.rate > 0 ? `<b>+${(S.rate * 100).toLocaleString(loc(), { maximumFractionDigits: S.rate < .01 ? 2 : 1 })}% ${t('detday')}</b>` : ''}</div><p>${S.tI > 3000 ? '' : t('detlow') + ' '}${t('detd')}</p></div></div>`;
}
function chart() { const c = $('#chart'); requestAnimationFrame(() => { if (!c.isConnected) return; const w = c.clientWidth, h = c.clientHeight, g = c.getContext('2d'); c.width = w * 2; c.height = h * 2; g.scale(2, 2); const d = S.hist, n = Math.max(1, d.length - 1); g.strokeStyle = '#ffffff1c'; for (let k = 0; k < 4; k++) { g.beginPath(); g.moveTo(0, 4 + k * (h - 8) / 3); g.lineTo(w, 4 + k * (h - 8) / 3); g.stroke(); } for (const [j, mx, col] of [[0, WORLD, '#e2323a'], [1, WORLD, '#cfc3bb'], [2, 100, '#2fd0ac']]) { g.strokeStyle = col; g.lineWidth = 2.5; g.lineJoin = 'round'; g.beginPath(); d.forEach((q, i) => g.lineTo(i / n * w, h - 4 - q[j] / mx * (h - 8))); g.stroke(); } }); }
app.addEventListener('click', e => {
  if (!sheet) return; const q = s => e.target.closest(s); let b;
  if ((e.target === $('#sheet') && !['draft', 'end', 'gift'].includes(sheet)) || q('[data-x]')) return closeSheet();
  if (b = q('[data-tab]')) { const l = tabRows(+b.dataset.tab).flatMap(r => STRAINS[S.type].b[r].t); node = (l.find(n => canBuy(S, n)) || l.find(n => !S.has[n.id]) || l[0]).id; snd('tap'); render(); $('#tree').scrollTo(0, 0); }
  else if (b = q('[data-n]')) { node = b.dataset.n; render(); }
  else if (q('#buyB')) { if (buy(S, node)) { snd('buy'); navigator.vibrate?.(15); dirty = true; render(); hud(); events(); save(); } }
  else if (q('#dropB')) { if (drop(S, node)) { snd('cure'); render(); hud(); } }
  else if (b = q('[data-card]')) { takeCard(S, b.dataset.card); snd('card'); events(); dirty = true; closeSheet(); save(); }
  else if (b = q('[data-c]')) { sel = +b.dataset.c; focus(sel); closeSheet(); card(); }
  else if (b = q('[data-sc]')) { set.scen = b.dataset.sc; if (HIST[set.scen]) set.type = HIST[set.scen].type; closeSheet(); keep(); snd('pop'); }
  else if (b = q('[data-zero]')) begin(b.dataset.zero);
  else if (b = q('[data-leg]')) { leg = b.dataset.leg; render(); }
  else if (q('#wearB')) { if (wear(leg)) { snd('buy'); render(); if (!S) title(); } }
  else if (q('#giftNo')) { S.gift = null; open('end'); }
  else if (q('#giftYes')) { const id = S.gift; S.gift = null; if (wear(id)) { snd('buy'); open('end'); } else { leg = id; open('leg'); } }
  else if (q('#swapB')) { if (swap(S)) { snd('card'); render(); save(); } }
  else if (q('#guideB')) { store.set('guide', {}); b = q('#guideB'); b.textContent = t('guideon'); b.disabled = true; }
  else if (b = q('[data-bk]')) { bookT = b.dataset.bk; render(); } else if (q('#bookB2')) { bookT = S.type; open('book'); } else if (q('#achB2')) open('ach'); else if (q('#gfxB')) { store.set('gfx', low3() ? 'high' : 'low'); HD.set(!low3()); dirty = true; render(); } else if (q('#musB')) { muteM = !muteM; store.set('muteM', muteM); audio(); mood(); render(); }
  else if (q('#fireB')) { sheet = null; $('#sheet').hidden = true; fire(-1); if (S.over) open('end'); }
  else if (q('#sndB')) { mute = !mute; store.set('mute', mute); render(); }
  else if (q('#langB')) { L = 1 - L; store.set('lang', L); document.documentElement.lang = loc(); render(); hud(); card(); if (S.start < 0) hint(); }
  else if (q('#fullB')) { try { document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen?.()?.then(() => screen.orientation?.lock?.('landscape')).catch(() => {}); } catch {} }
  else if (q('#howB2')) open('how'); else if (q('#quitB')) { store.set('save4', null); S.over ||= 'quit'; leave(); } else if (q('#againB')) leave();
});

/* ---------- news ---------- */
let newsT = 0, newsP = 0;
function say(s, cls = '', ms = 4200, pr = 1) { const now = performance.now(); if (now < newsT && pr < newsP) return; const n = $('#news'); n.className = cls; n.firstChild.textContent = s; n.firstChild.style.opacity = 1; newsT = now + ms; newsP = pr; }
function events() {
  const list = S.ev; S.ev = [];
  for (const e of list) {
    const c = e.i >= 0 ? cn(e.i) : '', P = (col, r) => pulses.push({ x: C[e.i].x, y: C[e.i].y, t: 0, c: col, r }), f = (el, en) => L ? en : el;
    if (e.k === 'react') say(`${c}: ${t('r' + S.react[e.i]).toLowerCase()}`, '', 2600, 2);
    if (e.k === 'seen') play('s_siren', .5); if (e.k === 'cure' || e.k === 'lab') play('s_radio', .5, 4000); if (e.k === 'fall') bus.sing || play('s_fall', .55, 14000); if (e.k === 'cured') play('s_bell', .6);
    if (e.k === 'new') { P('#ff5a4e'); say(f(`Πρώτο κρούσμα: ${c}`, `First case: ${c}`), '', 2600, 1); }
    if (e.k === 'seen') { say(f(`Οι γιατροί το ονόμασαν: ${S.name}. Η AEGIS ξεκινά έρευνα`, `Doctors have named it: ${S.name}. AEGIS begins research`), 'hot', 6000, 5); snd('bad'); }
    if (e.k === 'shut') say(`${c}: ${f('κλείνουν ' + { air: 'τα αεροδρόμια', sea: 'τα λιμάνια', land: 'τα σύνορα' }[e.w], T[e.w][1].toLowerCase() + ' closed')}`, '', 2600, 2);
    if (e.k === 'cure') { say(f(`Η θεραπεία είναι έτοιμη κατά ${e.m}%`, `The cure is ${e.m}% ready`), 'hot', 5000, 5); snd('bad'); }
    if (e.k === 'cured') { say(f('Η θεραπεία είναι έτοιμη. Οι δόσεις φεύγουν', 'The cure is ready. Doses are on the way'), 'hot', 8000, 6); snd('bad'); }
    if (e.k === 'lab') { P('#2fd0ac'); say(f(`Η AEGIS ανοίγει εργαστήριο: ${c}`, `AEGIS opens a lab: ${c}`), 'hot', 4500, 4); }
    if (e.k === 'col') { const big = C[e.i].p > 4e7, n = e.n; if (n === 1 && big) say(f(`${c}: τα νοσοκομεία δεν δέχονται άλλους`, `${c}: hospitals are turning people away`), '', 3000, 2);
      if (n === 2) { say(f(`${c}: ταραχές στους δρόμους`, `${c}: riots in the streets`), 'hot', 3200, big ? 4 : 2); P('#ff9a3c', 26); if (big) play('s_siren', .35, 9000); } if (n === 3) { say(f(`${c}: ο στρατός κλείνει τις πόλεις`, `${c}: the army seals the cities`), 'hot', 3200, big ? 4 : 2); if (big) play('s_radio', .5, 5000); } if (e.i === sel) card(); }
    if (e.k === 'season' && Math.abs(SEASON[S.type]) > .05) say(e.n ? f(`Χειμώνας στον βορρά, καλοκαίρι στον νότο. ${S.name}: πιο ${SEASON[S.type] > 0 ? 'εύκολα στον βορρά' : 'εύκολα στον νότο'}`, `Winter in the north, summer in the south. ${S.name} spreads better in the ${SEASON[S.type] > 0 ? 'north' : 'south'}`) : f(`Καλοκαίρι στον βορρά, χειμώνας στον νότο. ${S.name}: πιο ${SEASON[S.type] > 0 ? 'εύκολα στον νότο' : 'εύκολα στον βορρά'}`, `Summer in the north, winter in the south. ${S.name} spreads better in the ${SEASON[S.type] > 0 ? 'south' : 'north'}`), '', 5200, 3);
    if (e.k === 'fall') say(f(`${c}: σιωπή. Κανείς δεν απαντά πια`, `${c}: silence. Nobody answers any more`), '', 3200, 3);
    if (e.k === 'mut') { say(f('Τυχαία μετάλλαξη: ', 'Free mutation: ') + tx(e.n.n), 'good', 4500, 4); snd('buy'); }
    if (e.k === 'combo') { say(`${t('combo')}: ${tx(e.c.n)}`, 'good', 5000, 6); snd('card'); }
    if (e.k === 'ready') { say(`${t('power')}: ${tx(STRAINS[S.type].pw.n)}. ${t('ready')}`, 'good', 5000, 4); snd('card'); }
    if (e.k === 'hatch') say(f('Τα αυγά εκκολάπτονται', 'The eggs are hatching'), 'good', 3000, 4);
    if (e.k === 'sab') { P('#2fd0ac'); say(f(`Φορείς έκαψαν το εργαστήριο της AEGIS: ${c}`, `Carriers burned down the AEGIS lab: ${c}`), 'good', 4500, 4); }
    if (e.k === 'power') { if (e.i >= 0) P('#ff5a4e', 90); say(tx(STRAINS[S.type].pw.n), 'good', 4000, 7); }
    if (e.k === 'offer') { snd('card'); open('draft'); }
    if (e.k === 'end') { const best = store.get('best3') || {}, k = S.type + S.diff; if (S.score > (best[k] || 0)) { S.rec = true; best[k] = S.score; store.set('best3', best); } store.set('save4', null); if (!bus.sing) play(S.over === 'win' ? 's_fall' : 's_bell', .8); speed = 0; achieve(); open('end'); }
  }
}

function headline() {
  const w = (S.tI + S.tD) / WORLD, d = S.tD / WORLD, k = S.tI < 5e4 ? null : d > .25 ? 'late' : w > .08 && stats(S).show > 4 ? 'mid' : 'early', list = k && Math.random() < .7 ? HEAD[k] : NEWS, i = pickW(NC, i => S.I[i] > 0 ? Math.sqrt(S.I[i]) : 0);
  if (i < 0) return; play('s_radio', .3, 6000); say(tx(list[Math.floor(Math.random() * list.length)]).replace('{c}', cn(i)).replace('{n}', S.name), '', 5600, 0);
}
function achieve() {
  if (!S || S.start < 0) return; const got = store.get('ach') || {}, was = Object.keys(got).length, win = S.over === 'win', prog = legacy(), give = (id, ok) => { if (ok && !got[id]) { got[id] = 1; const a = ACH.find(a => a.id === id); newsT = 0; say(`${t('newach')}: ${tx(a.n)}`, 'good', 5200, 8); play('s_bell', .4, 3000); } };
  if (win && !S.counted) { S.counted = 1; prog.w = (prog.w || 0) + 1; const id = drawPerk(prog.perks); if (id) { prog.perks.push(id); S.gift = leg = id; } } /* every win opens one perk */
  if (win) { const nx = ORDER[ORDER.indexOf(S.type) + 1]; if (nx && !prog.s[S.type]) { S.opened = nx; set.type = nx; set.scen = 'std'; store.set('set3', set); } prog.s[S.type] = 1; if (HIST[S.scen]) prog.h[S.scen] = 1; store.set('prog', prog); }
  give('first', 1); give('c50', S.nCountries >= 50); give('all', S.nCountries >= NC); give('bn', S.tI > WORLD / 8); give('quiet', !S.seen && S.nCountries >= 100); give('lab5', S.broke >= 5); give('combo6', S.combos.length >= 6); give('form3', formOf(S) === 3); give('gl', S.hit[IX.GL] > 0);
  give('win', win); give('brutal', win && S.diff === 2); give('fast', win && S.day < 700); give('late', win && S.cure > 90); give('pure', win && Object.keys(S.has).length <= 12); give('hist', win && !!HIST[S.scen]); give('hist6', Object.keys(prog.h).length >= 6); give('six', Object.keys(prog.s).length >= 6); give('lose', S.over === 'cure');
  if (Object.keys(got).length !== was) store.set('ach', got);
}
/* ---------- clock ---------- */
let last = 0, guideT = 0, hudT = 0, saveT = 0, mapT = 0;
function frame(now) {
  requestAnimationFrame(frame); if (S && !tip && now > guideT) { guideT = now + 400; guide(); } const dt = Math.min(.1, (now - last) / 1000); last = now; if (!S) return;
  if (speed && !sheet && !S.over) { acc += dt * speed * 2.2; while (acc >= 1 && !sheet && !S.over) { acc -= 1; step(S); if (S.ev.length) events(); }
    { const auto = perk(S, 'chemo'); for (let k = S.orbs.length - 1; k >= 0; k--) { const o = S.orbs[k]; o.t += dt; if (auto && o.t > 3) burst(o, true); else if (o.t > 12) S.orbs.splice(k, 1); } }
    if (now - hudT > 300) { hudT = now; hud(); if (sel >= 0) card(); } if (now - saveT > 6000) { saveT = now; save(); achieve(); mood(); const d = S.tD / WORLD; if (S.tI > 1e6 && stats(S).sev > 0 && Math.random() < .4) play(Math.random() < .5 ? 's_cough1' : 's_cough2', .22 + Math.random() * .2); if (d > .3 && d < .7 && Math.random() < .35) play('s_whisper', .3 + d * .3); }
    if (now > newsT && newsT) { if (now > newsT + 7000) headline(); else $('#news span').style.opacity = 0; } }
  else if (now > newsT && newsT) $('#news span').style.opacity = 0;
  if (sheet === 'evo') return; if (CITY.on) { if (now - mapT > (low3() ? 45 : 24)) { mapT = now; CITY.draw(now); } } else if (dirty || now - mapT > 90) { dirty = false; mapT = now; drawMap(now); } drawFx(now / 1000, acc);
}
addEventListener('resize', layout); document.addEventListener('visibilitychange', () => { mood(); if (document.hidden && S) { save(); if (speed) setSpeed(0); } }); window.claude?.hot?.snapshot?.(() => { save(); return {}; });
/* the back button of the phone, and Escape on a computer: one step back. False means there is nowhere left to go */
window.onBack = () => { if (tip) { endTip(); return true; } if (sheet) { if (sheet === 'end') leave(); else if (sheet === 'gift') { S.gift = null; open('end'); } else if (sheet !== 'draft') closeSheet(); return true; } if (S && (CITY.on || CITY.busy)) { CITY.close(); return true; } if (S) { if (aim) { aim = false; newsT = 0; setSpeed(held); } else if (sel >= 0) { sel = -1; card(); dirty = true; } else open('menu'); return true; } return false; };
addEventListener('keydown', e => { if (e.target.id === 'nm') return; if (e.key === 'Escape') window.onBack(); else if (e.key === ' ' && S && !sheet && S.start >= 0) { e.preventDefault(); setSpeed(speed ? 0 : held); } else if (/^[1-4]$/.test(e.key) && S && !sheet && S.start >= 0) setSpeed([0, 1, 2, 4][e.key - 1]); });
window.__omega = { cam: (i, z) => { V.x = C[i].x; V.y = C[i].y; V.z = z; clampV(); dirty = true; }, setS: v => { S = v; show(true); fit(true); }, setL: v => { L = v; }, shut: () => { sheet = null; $('#evo').hidden = true; }, leave, aud: () => [AC?.state, Object.keys(buf).length, bus.a?.g.gain.value, bus.b?.g.gain.value, bus.c?.g.gain.value, bus.sing], get S() { return S; }, step, events, hud, open, closeSheet, setSpeed, card, render, dirty: () => dirty = true, sel: i => { sel = i; card(); dirty = true; }, node: n => { node = n; }, scr: i => [sx(C[i].x), sy(C[i].y)], orb: o => orbPos(o), focus, CITY, HD, enterCity, get V() { return V; } };
layout(); title(); if (news) open('beta'); requestAnimationFrame(frame); loadAll().then(() => $('#load').remove()).catch(e => { console.error(e); $('#load span').textContent = L ? 'The map did not load. Reload the page.' : 'Ο χάρτης δεν φόρτωσε. Άνοιξε ξανά τη σελίδα.'; });
}
