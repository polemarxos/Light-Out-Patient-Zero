// Finds a newer version on GitHub, downloads it in the background and puts it in when the player says so, or when the game closes.
// Installed game: electron-updater runs the new installer silently. Portable game: the new zip is unpacked over the old folder.
const { app, ipcMain, net, shell } = require('electron');
const fs = require('fs'), path = require('path'), crypto = require('crypto'), { spawn } = require('child_process');
const REPO = 'https://github.com/polemarxos/Light-Out-Patient-Zero', TEST = process.env.LO_FEED; // LO_FEED: another address, only for the test in tools/update-test.ps1
const FEED = TEST ? TEST + '/feed.json' : 'https://raw.githubusercontent.com/polemarxos/Light-Out-Patient-Zero/main/hub/feed.json';
const dir = path.dirname(process.execPath), installed = fs.existsSync(path.join(dir, `Uninstall ${app.getName()}.exe`));
let tell = () => {}, st = { s: '' }, busy = false, zip = null, up = null;
const log = (...a) => { try { fs.appendFileSync(path.join(app.getPath('userData'), 'update.log'), new Date().toISOString() + ' ' + a.join(' ') + '\n'); } catch {} };
const set = o => { if (o.s !== st.s) log(o.s, o.v || st.v || ''); st = { ...st, ...o }; tell(st); if (st.s === 'ready' && process.env.LO_AUTO) setTimeout(go, 3000); };
const newer = (a, b) => { const x = a.split('.').map(Number), y = b.split('.').map(Number); for (let i = 0; i < 3; i++) if (x[i] !== y[i]) return x[i] > y[i]; return false; };

function withInstaller() {
  up = require('electron-updater').autoUpdater; up.autoDownload = true; up.autoInstallOnAppQuit = true; up.logger = { info: m => log(m), warn: m => log('warn', m), error: m => log('error', m), debug() {} };
  if (TEST) up.setFeedURL({ provider: 'generic', url: TEST });
  up.on('update-available', i => set({ s: 'load', v: i.version, p: 0, mb: Math.round((i.files?.[0]?.size || 0) / 1e6) }));
  up.on('update-not-available', () => set({ s: 'none' }));
  up.on('download-progress', p => { const n = Math.floor(p.percent); if (n !== st.p) set({ s: 'load', p: n }); });
  up.on('update-downloaded', i => set({ s: 'ready', v: i.version }));
  up.on('error', e => { log('error', e); if (st.v) set({ s: 'err' }); });
}
async function portable() {
  let f = null; for (let go = 0; !f; go++) try { const r = await net.fetch(FEED, { cache: 'no-store' }); if (!r.ok) throw Error('answer ' + r.status); f = await r.json(); } catch (e) { if (go >= 4) throw e; log('feed', e && e.message); await new Promise(r => setTimeout(r, 5000 << go)); } // GitHub sometimes says no for a moment
  const w = f.windows; if (!newer(f.versionName, app.getVersion()) || !w) return set({ s: 'none' });
  if (!TEST && !w.zip.startsWith(REPO + '/')) throw Error('odd address');
  try { fs.accessSync(dir, fs.constants.W_OK); } catch { return set({ s: 'new', v: f.versionName, mb: Math.round(w.size / 1e6) }); } // no right to write here: the button opens the page
  const to = path.join(app.getPath('userData'), 'update.zip'), sum = () => new Promise((a, b) => { const h = crypto.createHash('sha256'); fs.createReadStream(to).on('data', d => h.update(d)).on('end', () => a(h.digest('hex'))).on('error', b); });
  if (!(fs.existsSync(to) && await sum() === w.sha256)) {
    set({ s: 'load', v: f.versionName, p: 0, mb: Math.round(w.size / 1e6) }); const r = await net.fetch(w.zip); if (!r.ok) throw Error('answer ' + r.status);
    const o = fs.createWriteStream(to); let n = 0; for await (const c of r.body) { if (!o.write(c)) await new Promise(k => o.once('drain', k)); n += c.length; const p = Math.floor(100 * n / w.size); if (p !== st.p) set({ s: 'load', p }); } await new Promise((a, b) => o.end(e => e ? b(e) : a()));
    if (await sum() !== w.sha256) { fs.rmSync(to, { force: true }); throw Error('the file is not whole'); }
  }
  zip = to; set({ s: 'ready', v: f.versionName });
}
// a small script waits until the program file is free (the game has closed), unpacks the new files over the old ones and opens the game again
function unpack(again) {
  const bat = path.join(app.getPath('userData'), 'update.cmd'), q = s => '"' + s.replace(/%/g, '%%') + '"';
  fs.writeFileSync(bat, ['@echo on', 'chcp 65001 >nul', 'set n=0', ':wait', `2>nul (call ) >>${q(process.execPath)}`, 'if errorlevel 1 (', '  ping -n 2 127.0.0.1 >nul', '  goto wait', ')', 'ping -n 3 127.0.0.1 >nul',
    ':put', `"%SystemRoot%\\System32\\tar.exe" -xf ${q(zip)} -C ${q(dir)}`, 'if not errorlevel 1 goto done', 'set /a n+=1', 'if %n% lss 8 (', '  ping -n 3 127.0.0.1 >nul', '  goto put', ')', 'goto open', ':done', `del ${q(zip)}`, ':open', again ? `start "" ${q(process.execPath)}` : 'rem', ''].join('\r\n'));
  zip = null; const out = fs.openSync(path.join(app.getPath('userData'), 'update-cmd.log'), 'w'); spawn(process.env.ComSpec || 'cmd.exe', ['/d', '/c', 'call', bat], { detached: true, stdio: ['ignore', out, out], windowsHide: true, cwd: app.getPath('userData') }).unref();
}
function go() {
  if (st.s === 'ready') { set({ s: 'work' }); setTimeout(() => { if (installed) up.quitAndInstall(true, true); else { unpack(true); app.quit(); } }, 600); }
  else if (st.s === 'new') shell.openExternal(REPO + '/releases/latest'); else check();
}
async function check() {
  if (busy || ['ready', 'work', 'load'].includes(st.s)) return; busy = true;
  try { if (installed) { if (!up) withInstaller(); await up.checkForUpdates(); } else await portable(); } catch (e) { log('error', e && e.stack || e); set({ s: st.v ? 'err' : '' }); } busy = false;
}
exports.start = win => {
  tell = o => { if (!win.isDestroyed()) win.webContents.executeJavaScript(`window.onUpdate&&window.onUpdate(${JSON.stringify(o)})`).catch(() => {}); };
  if (!app.isPackaged || process.platform !== 'win32' || (process.env.LO_SHOT && !TEST)) return;
  log('start', app.getVersion(), installed ? 'installed' : 'portable', dir); ipcMain.on('update-go', go); win.webContents.on('did-finish-load', () => tell(st)); setTimeout(check, 4000); setInterval(check, 3 * 3600e3);
  app.on('will-quit', () => { if (zip) unpack(false); });
};
