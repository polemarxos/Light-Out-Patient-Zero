// A window around the game in /web. The page gets its own address (app://game), so saves and sounds work as on the web.
const { app, BrowserWindow, protocol, net, shell, Menu } = require('electron');
const path = require('path'), fs = require('fs'), { pathToFileURL } = require('url');
protocol.registerSchemesAsPrivileged([{ scheme: 'app', privileges: { standard: true, secure: true, supportFetchAPI: true, stream: true } }]);
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');
if (!app.requestSingleInstanceLock()) app.quit();
app.userAgentFallback = app.userAgentFallback + ' LightsOutApp'; // the map servers want to know who asks
let win = null, quitting = false; app.on('before-quit', () => { quitting = true; });
const prefs = () => path.join(app.getPath('userData'), 'window.json');
const read = () => { try { return JSON.parse(fs.readFileSync(prefs(), 'utf8')); } catch { return { full: true }; } };
function open() {
  const root = path.join(__dirname, 'web'), p = read();
  protocol.handle('app', r => {
    const f = path.normalize(path.join(root, decodeURIComponent(new URL(r.url).pathname)));
    return f === root || f.startsWith(root + path.sep) ? net.fetch(pathToFileURL(f).toString()) : new Response('', { status: 404 });
  });
  Menu.setApplicationMenu(null);
  win = new BrowserWindow({ width: 1280, height: 720, minWidth: 800, minHeight: 450, backgroundColor: '#0d0709', show: false, fullscreen: p.full, title: 'Lights Out: Patient Zero', icon: path.join(__dirname, 'icon.png'),
    webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, sandbox: true, nodeIntegration: false, spellcheck: false } });
  win.once('ready-to-show', () => win.show());
  const keep = () => { try { fs.writeFileSync(prefs(), JSON.stringify({ full: win.isFullScreen() })); } catch {} };
  win.on('enter-full-screen', keep); win.on('leave-full-screen', keep);
  win.webContents.on('before-input-event', (e, k) => { if (k.type === 'keyDown' && (k.key === 'F11' || (k.key === 'Enter' && k.alt))) { win.setFullScreen(!win.isFullScreen()); e.preventDefault(); } });
  // before the window closes, the progress goes to the cloud (at most 4 seconds; nothing of this when the program itself closes for an update)
  let bye = false; win.on('close', e => { if (bye || quitting) return; e.preventDefault(); bye = true; win.hide(); Promise.race([win.webContents.executeJavaScript('window.__bye && window.__bye()').catch(() => {}), new Promise(r => setTimeout(r, 4000))]).then(() => win.destroy()); });
  const outside = u => { if (/^https:\/\//.test(u)) shell.openExternal(u); };
  win.webContents.setWindowOpenHandler(({ url }) => { outside(url); return { action: 'deny' }; });
  win.webContents.on('will-navigate', (e, u) => { if (!u.startsWith('app://game/')) { e.preventDefault(); outside(u); } });
  // everything is laid out for 1280 x 720 and grows with the window, so texts stay readable on large screens
  const scale = () => { const [w, h] = win.getContentSize(); win.webContents.setZoomFactor(Math.max(1, Math.min(w / 1280, h / 720))); };
  win.on('resize', scale); win.webContents.on('did-finish-load', scale); win.webContents.on('dom-ready', scale);
  win.loadURL('app://game/index.html'); require('./update').start(win);
  if (process.env.LO_SHOT) setTimeout(async () => { fs.writeFileSync(process.env.LO_SHOT, (await win.webContents.capturePage()).toPNG()); console.log(await win.webContents.executeJavaScript("JSON.stringify([!document.querySelector('#load'),document.querySelectorAll('#types button').length,navigator.userAgent])")); app.quit(); }, +process.env.LO_WAIT || 9000);
}
app.on('second-instance', () => { if (win) { if (win.isMinimized()) win.restore(); win.focus(); } });
app.whenReady().then(open);
app.on('window-all-closed', () => app.quit());
